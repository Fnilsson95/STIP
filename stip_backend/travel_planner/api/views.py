"""
View Configuration:

A view is a python function (or class) that:
1. Receives the HTTP request
2. Does some logic:
    * Calls ResRobot API
    * Reads/writes to the database
    * processes data
3. Returns a response
"""

import os
from pathlib import Path
import requests  # to make HTTP calls
from django.http import JsonResponse  # to return JSON back to client
from django.views.decorators.http import require_GET  # ensure this view only accepts GET requests
import sqlite3  # SQLite access
from datetime import datetime  # to calculate hour and day_of_week
from django.db import connection
from decouple import config


# Initialize base url for ResRobot API
RESROBOT_STOP_SEARCH_URL = "https://api.resrobot.se/v2.1/location.name"
RESROBOT_TRIP_SEARCH_URL = "https://api.resrobot.se/v2.1/trip"

# ML prediction service URL
ML_SERVICE_URL = config(
    "ML_SERVICE_URL",
    default="http://ml-service-loadbalancer",
)

# Function to get API KEY
def get_api_key():
    key = config("RESROBOT_API_KEY", default="")
    if not key:
        raise RuntimeError("RESROBOT_API_KEY not set")
    return key

# Helper function to convert ISO duration to total minutes in int
def duration_iso_to_minutes(iso: str) -> int | None:
    """
    Turn a duration string from ResRobot (like "PT11M" OR "PT1H5M")
    into a total minutes as an integer
    Returns None if the input is missing or invalid
    """

    if not iso or not iso.startswith("PT"):
        return None

    minutes = 0
    number = ""

    # Slice and skip 2 first characters (PT)
    # Example --> iso = "PT1H5M"
    for char in iso[2:]:
        if char.isdigit():
            # Build up the number until we hit a unit (H or M)
            number += char
        else:
            # When we hit a letter, we know the unit of the number we collected
            if not number:
                continue
            value = int(number)
            if char == "H":
                minutes += value * 60
            elif char == "M":
                minutes += value
            # Reset the number buffer for the next part
            number = ""

    # If we never added anything, return None
    return minutes or None


# Calculate the season number for date in search
def compute_season(dt: datetime) -> int:
    """
    Map month -> season code used by the ML pipeline.
    0. winter (Dec–Feb), 1: spring (Mar–May), 2: summer (Jun–Aug), 3: autumn (Sep–Nov)
    """
    m = dt.month
    if m in (12, 1, 2):
        return 0
    if m in (3, 4, 5):
        return 1
    if m in (6, 7, 8):
        return 2
    return 3


# Function to call ml_service and return json response
def call_ml_service(features: dict) -> tuple[int | None, str | None, float | None]:
    """
    Call the ml_service with feature payload and
    returns is_late, confidence_score, predicted_delay_seconds

    features contain:
      - date
      - route_id
      - route_type
      - route_direction
      - hour
      - day_of_week
      - stop_sequence
      - season
    """

    predict_url = f"{ML_SERVICE_URL}/api/ml/predict/"

    try:
        # Send JSON payload with features to ML service
        resp = requests.post(predict_url, json=features, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        # Extract fields
        is_late = data.get("is_late")
        confidence_score = data.get("confidence_score")
        predicted_delay = data.get("predicted_delay_seconds")

        return is_late, confidence_score, predicted_delay

    except Exception as e:
        # For now we jsut log and return None values
        print("Error calling ML prediction API:", e)
        return None, None, None


def get_hist_delay_for_line(line_name: str) -> float | None:
    """
    Look up the precomputed historical delay for a given line_name
    from the bus_data table in PostgreSQL.
    """
    if not line_name:
        return None

    key = str(line_name).strip()

    try:
        from django.db import connections
        with connections['ml_db'].cursor() as cur:
            cur.execute(
                """
                SELECT hist_avg_delay
                FROM bus_data
                WHERE TRIM(line_name) = %s
                LIMIT 1
                """,
                [key],
            )
            row = cur.fetchone()
    except Exception as e:
        print("[delay_lookup] ERROR when querying DB:", e)
        return None

    if not row:
        print(f"[delay_lookup] No hist_avg_delay found for line_name='{key}'")
        return None

    hist_value = row[0]
    print(f"[delay_lookup] line_name='{key}' -> hist_avg_delay={hist_value}")

    return float(hist_value)


def get_delays_for_line_time(
    line_name: str,
    origin_date: str | None,
    origin_time: str | None,
    stop_sequence: int | None = None,
) -> tuple[float | None, float | None]:
    """
    Look up ground_truth and hist_avg_delay from PostgreSQL bus_data table.
    """
    if not line_name or not origin_date or not origin_time:
        return (None, None)

    # Parse date+time
    try:
        dt = datetime.strptime(f"{origin_date} {origin_time}", "%Y-%m-%d %H:%M:%S")
    except ValueError:
        try:
            dt = datetime.strptime(f"{origin_date} {origin_time}", "%Y-%m-%d %H:%M")
        except ValueError as e:
            print("Failed to parse datetime:", e)
            return None, None

    hour = dt.hour
    day_of_week = dt.weekday()
    key_line = str(line_name).strip()

    try:
        from django.db import connections
        with connections['ml_db'].cursor() as cur:
            base_query = """
                SELECT ground_truth, hist_avg_delay
                FROM bus_data
                WHERE TRIM(line_name) = %s
                  AND hour = %s
                  AND day_of_week = %s
            """
            params = [key_line, hour, day_of_week]

            if stop_sequence is not None:
                base_query += " AND stop_sequence = %s"
                params.append(stop_sequence)

            base_query += " ORDER BY stop_sequence ASC LIMIT 1"

            cur.execute(base_query, params)
            row = cur.fetchone()
    except Exception as e:
        print("ERROR when querying DB:", e)
        return None, None

    if not row:
        print(
            f"No row for line='{key_line}', "
            f"hour={hour}, day_of_week={day_of_week}, stop_sequence={stop_sequence}"
        )
        return None, None

    ground_truth, hist_delay = row
    gt_val = float(ground_truth) if ground_truth is not None else None
    hist_val = float(hist_delay) if hist_delay is not None else None

    return gt_val, hist_val

def build_trip_legs(journeys: list[dict]) -> list[dict]:
    """
    Build a list of legs (walk + bus) with delay information
    for each SL bus leg (arrival at the leg's destination stop).

    The result is a list of dictionaries that the frontend can render step by step:
    walk parts and bus parts with delay predictions
    """
    legs: list[dict] = []

    # Loop over each "Leg" in the ResRobot API response
    for journey in journeys:
        j_type = journey.get("type")
        origin = journey.get("Origin", {}) or {}
        destination = journey.get("Destination", {}) or {}

        # Basic info that all legs share
        leg_base = {
            "type": j_type,
            "originName": origin.get("name"),
            "destinationName": destination.get("name"),
            "originTime": origin.get("time"),
            "originDate": origin.get("date"),
            "destinationTime": destination.get("time"),
            "destinationDate": destination.get("date"),
        }

        # Non-public-transport legs (I.e WALK) – no delay info
        if j_type != "JNY":
            mode = "walk" if j_type == "WALK" else "other"

            leg = {
                **leg_base,
                "mode": mode,
                "lineName": None,
                "lineId": None,
                "groundTruthDelay": None,
                "histAvgDelaySeconds": None,
                "mlIsLate": None,
                "mlConfidenceScore": None,
                "mlPredictedDelaySeconds": None,
            }
            legs.append(leg)
            continue

        products = journey.get("Product") or []
        if isinstance(products, dict):
            products = [products]

        bus_product = None
        for p in products:
            cat_code = str(p.get("catCode") or "")
            operator_code = str(p.get("operatorCode") or "")
            if cat_code == "7" and operator_code == "275":
                bus_product = p
                break

        line_name = None
        line_id = None
        if bus_product:
            line_name = (
                bus_product.get("displayNumber")
                or bus_product.get("line")
                or bus_product.get("num")
                or bus_product.get("name")
            )
            line_id = bus_product.get("lineId") or bus_product.get("num")

        # Stops along this leg
        stops_data = journey.get("Stops", {}).get("Stop")
        if isinstance(stops_data, dict):
            stops_data = [stops_data]

        # If we cannot resolve this as an SL bus leg, still add a generic JNY leg
        if not line_name or not line_id or not isinstance(stops_data, list) or not stops_data:
            leg = {
                **leg_base,
                "mode": "bus" if bus_product else "other",
                "lineName": line_name,
                "lineId": line_id,
                "groundTruthDelay": None,
                "histAvgDelaySeconds": None,
                "mlIsLate": None,
                "mlConfidenceScore": None,
                "mlPredictedDelaySeconds": None,
            }
            legs.append(leg)
            continue

        # Find the destination stop within the stop list
        dest_id = destination.get("id") or destination.get("extId")
        dest_name = destination.get("name")

        dest_index: int | None = None
        for idx, s in enumerate(stops_data):
            s_id = s.get("id") or s.get("extId")
            s_name = s.get("name")
            if (dest_id and s_id == dest_id) or (dest_name and s_name == dest_name):
                dest_index = idx
                break

        if dest_index is None:
            dest_index = len(stops_data) - 1

        dest_stop = stops_data[dest_index]
        stop_sequence = dest_index + 1

        date = dest_stop.get("arrDate") or dest_stop.get("depDate")
        time = dest_stop.get("arrTime") or dest_stop.get("depTime")

        dt = None
        if date and time:
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
                try:
                    dt = datetime.strptime(f"{date} {time}", fmt)
                    break
                except ValueError:
                    continue

        hour: int | None = dt.hour if dt else None
        day_of_week: int | None = dt.weekday() if dt else None
        season: int | None = compute_season(dt) if dt else None

        # Historical delay from DB for this stop
        gt_val: float | None = None
        hist_val: float | None = None
        if line_name and date and time:
            gt_val, hist_val = get_delays_for_line_time(
                line_name, date, time, stop_sequence=stop_sequence
            )

        # ML prediction for this stop
        ml_is_late: int | None = None
        ml_confidence: str | None = None
        ml_delay: float | None = None

        route_direction_raw = (
            journey.get("directionId")
            or journey.get("dir")
            or journey.get("direction")
        )
        try:
            route_direction: int | None = int(route_direction_raw)
        except (TypeError, ValueError):
            route_direction = 0  # safe default

        # route_type is always 700 for buses
        route_type: int | None = 700

        if dt and hour is not None and day_of_week is not None:
            ml_features = {
                "date": date,
                "route_id": line_id,
                "route_type": route_type,
                "route_direction": route_direction,
                "hour": hour,
                "day_of_week": day_of_week,
                "stop_sequence": stop_sequence,
                "season": season,
                "line_name": line_name,
                "hist_avg_delay": hist_val,
            }
            (
                ml_is_late,
                ml_confidence,
                ml_delay,
            ) = call_ml_service(ml_features)

        leg = {
            **leg_base,
            "mode": "bus",
            "lineName": line_name,
            "lineId": line_id,
            "groundTruthDelay": gt_val,
            "histAvgDelaySeconds": hist_val,
            "mlIsLate": ml_is_late,
            "mlConfidenceScore": ml_confidence,
            "mlPredictedDelaySeconds": ml_delay,
        }
        legs.append(leg)

    return legs


def fetch_stops_by_name(query: str) -> list[dict]:
    """
    Call ResRobot and return a simple list of stops
    Only keep stops which have BUS traffic (products bit 128).
    """

    # Build ResRobot URL query parameters
    params = {
        "input": query,
        "format": "json",
        "accessId": get_api_key(),
    }

    response = requests.get(RESROBOT_STOP_SEARCH_URL, params=params, timeout=5)
    response.raise_for_status()

    data = response.json()
    full_data_list = data.get("stopLocationOrCoordLocation")
    if full_data_list is None:
        full_data_list = data.get("StopLocation", [])

    if isinstance(full_data_list, dict):
        full_data_list = [full_data_list]

    stops: list[dict] = []
    BUS_BIT = 128  # from Trafiklab "common request products": buses

    for item in full_data_list:
        # In stopLocationOrCoordLocation, actual data is under "StopLocation"
        stop = item.get("StopLocation") if isinstance(item, dict) else None
        if not stop:
            # Might already be a StopLocation object
            stop = item if isinstance(item, dict) else None
        if not stop:
            continue

        # Filter to only stops that have buses (products bit 128 set)
        products_mask_raw = stop.get("products")
        try:
            products_mask = int(products_mask_raw)
        except (TypeError, ValueError):
            products_mask = 0

        if products_mask & BUS_BIT == 0:
            # This stop has no bus traffic, skip it
            continue

        stops.append(
            {
                "extId": stop.get("extId"),
                "name": stop.get("name"),
            }
        )

    return stops


def find_best_stop(query: str) -> dict | None:
    """
    Pick the best matching stop for the input name, or None if none was found.
    1. Try exact name match
    2. Fallback: first result

    fetch_stops_by_name already restricts this to bus stops.
    """

    stops = fetch_stops_by_name(query)
    if not stops:
        return None

    q_lower = query.lower()

    # Try to find an exact (case-insensitive) match on the name
    for stop in stops:
        name = (stop.get("name") or "").lower()
        if name == q_lower:
            return stop

    return stops[0]


def get_trips_for_ids(
        origin_id: str,
        dest_id: str,
        date: str | None = None,
        time: str | None = None,
) -> list[dict]:
    """
    Call ResRobot trip API for given origin/dest extIds and return simplified trips.

    Request only buses (products=128) from SL (operators=275).
    From the returned trips, only keep trips that contain an SL BUS
    (catCode == "7", operatorCode == "275").
    """

    # Query parameters for ResRobot trip search
    params = {
        "format": "json",
        "originId": origin_id,
        "destId": dest_id,
        "passlist": "true",
        "showPassingPoints": "true",
        "accessId": get_api_key(),
        # Request only bus products and SL as operator
        "products": "128",
        "operators": "275",
    }

    if date:
        params["date"] = date
    if time:
        params["time"] = time

    response = requests.get(RESROBOT_TRIP_SEARCH_URL, params=params, timeout=5)
    response.raise_for_status()

    data = response.json()
    raw_trips = data.get("Trip", [])

    trips: list[dict] = []

    # Process each trip returned by ResRobot
    for raw_trip in raw_trips:
        origin = raw_trip.get("Origin", {}) or {}
        destination = raw_trip.get("Destination", {}) or {}

        # Use real-time duration
        duration_iso = raw_trip.get("duration") or raw_trip.get("rtDuration")
        duration_minutes = duration_iso_to_minutes(duration_iso)

        journeys = raw_trip.get("LegList", {}).get("Leg", [])
        if isinstance(journeys, dict):
            journeys = [journeys]

        # Build detailed step-by-step legs (walk + bus) for this trip
        legs = build_trip_legs(journeys)

        # Identify the main SL bus leg for this trip (first JNY leg that is SL bus)
        main_journey = None
        main_product = None

        for journey in journeys:
            # Only consider public transport legs
            if journey.get("type") != "JNY":
                continue

            products = journey.get("Product") or []
            if isinstance(products, dict):
                products = [products]

            for p in products:
                cat_code = str(p.get("catCode") or "")
                operator_code = str(p.get("operatorCode") or "")

                # catCode=7 => bus, operator 275 => SL
                is_bus = cat_code == "7"
                is_sl = operator_code == "275"

                if is_bus and is_sl:
                    main_journey = journey
                    main_product = p
                    break

            if main_journey:
                break

        # If this trip has no SL bus leg at all, skip it
        if not main_journey or not main_product:
            continue

        num_stops = None
        line_name = None
        line_id = None

        # Count stops on this SL bus journey
        stops_data = main_journey.get("Stops", {}).get("Stop")
        if isinstance(stops_data, dict):
            stops_data = [stops_data]
        if isinstance(stops_data, list):
            num_stops = len(stops_data)

        # Extract line info from the chosen Product.
        # Prefer numeric line identifiers for DB lookup (I.e. "1").
        line_name = (
            main_product.get("displayNumber")
            or main_product.get("line")
            or main_product.get("num")
            or main_product.get("name")
        )
        line_id = main_product.get("lineId") or main_product.get("num")

        ground_truth_delay: float | None = None
        hist_delay_seconds: float | None = None

        # placeholders for ML result
        ml_is_late: int | None = None
        ml_confidence_score: str | None = None
        ml_predicted_delay_seconds: float | None = None

        # Try to get trip-level delay from the last SL bus leg
        for leg in reversed(legs):
            if leg.get("mode") == "bus":
                ground_truth_delay = leg.get("groundTruthDelay")
                hist_delay_seconds = leg.get("histAvgDelaySeconds")
                ml_is_late = leg.get("mlIsLate")
                ml_confidence_score = leg.get("mlConfidenceScore")
                ml_predicted_delay_seconds = leg.get("mlPredictedDelaySeconds")
                break

        origin_date = origin.get("date")
        origin_time = origin.get("time")

        # Historical label & avg
        if line_name and origin_date and origin_time and hist_delay_seconds is None:
            gt_val, hist_val = get_delays_for_line_time(
                line_name, origin_date, origin_time
            )
            ground_truth_delay = gt_val
            hist_delay_seconds = hist_val

        if hist_delay_seconds is None and line_name:
            hist_delay_seconds = get_hist_delay_for_line(line_name)

        # Build features for ML and call ml_service
        dt: datetime | None = None
        if origin_date and origin_time:
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
                try:
                    dt = datetime.strptime(f"{origin_date} {origin_time}", fmt)
                    break
                except ValueError:
                    continue

        hour: int | None = dt.hour if dt else None
        day_of_week: int | None = dt.weekday() if dt else None
        season: int | None = compute_season(dt) if dt else None

        # route_type is always 700 for buses
        route_type: int | None = 700

        # stop_sequence for the origin stop within this Leg
        stop_sequence: int | None = None
        if isinstance(stops_data, list):
            origin_ext = origin.get("id") or origin.get("extId")
            origin_name = origin.get("name")
            for idx, s in enumerate(stops_data, start=1):
                s_ext = s.get("id") or s.get("extId")
                s_name = s.get("name")
                if (origin_ext and s_ext == origin_ext) or (
                    origin_name and s_name == origin_name
                ):
                    stop_sequence = idx
                    break
            if stop_sequence is None and stops_data:
                # treat origin as first stop
                stop_sequence = 1

        # route_direction from journey metadata
        route_direction_raw = (
            main_journey.get("directionId")
            or main_journey.get("dir")
            or main_journey.get("direction")
        )
        try:
            route_direction: int | None = int(route_direction_raw)
        except (TypeError, ValueError):
            route_direction = 0  # safe default

        # Only call ML if we have the key features and no leg-level ML
        if (
            dt
            and line_id
            and stop_sequence is not None
            and ml_predicted_delay_seconds is None
        ):
            ml_features = {
                "date": origin_date,
                "route_id": line_id,
                "route_type": route_type,
                "route_direction": route_direction,
                "hour": hour,
                "day_of_week": day_of_week,
                "stop_sequence": stop_sequence,
                "season": season,
                "line_name": line_name,
                "hist_avg_delay": hist_delay_seconds,
            }
            (
                ml_is_late,
                ml_confidence_score,
                ml_predicted_delay_seconds,
            ) = call_ml_service(ml_features)

        trips.append(
            {
                "originName": origin.get("name"),
                "destinationName": destination.get("name"),
                "totalDuration": duration_iso,
                "totalDurationMinutes": duration_minutes,
                "numStops": num_stops,
                "lineName": line_name,
                "lineId": line_id,
                "originTime": origin_time,
                "originDate": origin_date,
                "destinationTime": destination.get("time"),
                "destinationDate": destination.get("date"),
                "groundTruthDelay": ground_truth_delay,
                "histAvgDelaySeconds": hist_delay_seconds,
                # ML prediction fields in response
                "mlIsLate": ml_is_late,
                "mlConfidenceScore": ml_confidence_score,
                "mlPredictedDelaySeconds": ml_predicted_delay_seconds,
                # Step by step legs/journeys (walk + bus with per-leg delays)
                "legs": legs,
            }
        )

    return trips

# /api/travel-planner/health/
@require_GET
def health_check(request):
    return JsonResponse({"status": "ok", "service": "travel-planner"}, status=200)

# /api/travel-planner/stops/search/
@require_GET
def stop_search(request):
    query = request.GET.get("q", "").strip()
    if not query:
        return JsonResponse({"error": "Missing query parameters"}, status=400)

    try:
        stops = fetch_stops_by_name(query)
    except requests.RequestException as e:
        return JsonResponse(
            {"error": "Failed to reach ResRobot", "details": str(e)},
            status=502,
        )

    # If filtering to bus stops removed everything, return error
    if not stops:
        return JsonResponse(
            {"error": "No bus stops found matching that query."},
            status=404,
        )

    return JsonResponse({"stops": stops}, status=200)


# /api/travel-planner/trips/search/
@require_GET
def trip_search(request):
    """
    API endpoint: /api/travel-planner/trips/search/?originId=<id>&destId=<id>
    Uses ResRobot extIds directly and returns a list of simplified trips.

    """
    origin_id = request.GET.get("originId")
    dest_id = request.GET.get("destId")
    date = request.GET.get("date")
    time = request.GET.get("time")

    if not origin_id or not dest_id:
        return JsonResponse({"error": "Missing query parameters"}, status=400)

    try:
        trips = get_trips_for_ids(origin_id, dest_id, date=date, time=time)
    except requests.RequestException as e:
        return JsonResponse(
            {"error": "Failed to reach ResRobot", "details": str(e)},
            status=502,
        )

    # return clear error when no SL bus trips were found
    if not trips:
        return JsonResponse(
            {"error": "No SL bus trips found between the given stops."},
            status=404,
        )

    return JsonResponse({"trips": trips}, status=200)


# /api/travel-planner/full-trip/search/
@require_GET
def full_trip_search(request):
    """
    GET /api/travel-planner/full-trip/search/?origin=Bropacken&destination=Celsiusgatan

    1. Look up origin and destination by NAME
    2. Retrieve their extIds
    3. Fetch trips between those extIds
    """

    origin_name = (request.GET.get("origin") or "").strip()
    dest_name = (request.GET.get("destination") or "").strip()
    search_date = request.GET.get("date")
    search_time = request.GET.get("time")

    if not origin_name or not dest_name:
        return JsonResponse(
            {"error": "Missing query parameters"}, status=400,
        )

    try:
        origin_stop = find_best_stop(origin_name)
        if not origin_stop:
            return JsonResponse(
                {"error": f"No bus stop found for origin `{origin_name}`"},
                status=404,
            )

        dest_stop = find_best_stop(dest_name)
        if not dest_stop:
            return JsonResponse(
                {"error": f"No bus stop found for destination `{dest_name}`"},
                status=404,
            )

        origin_id = origin_stop["extId"]
        dest_id = dest_stop["extId"]

        trips = get_trips_for_ids(
            origin_id,
            dest_id,
            date=search_date,
            time=search_time,)

        # error when no SL bus trips exist between these stops
        if not trips:
            return JsonResponse(
                {
                    "error": (
                        "No SL bus trips found between the selected stops. "
                        "Try a different time or nearby bus stops."
                    )
                },
                status=404,
            )

    except requests.RequestException as e:
        return JsonResponse(
            {"error": "Failed to reach ResRobot", "details": str(e)},
            status=502,
        )

    return JsonResponse(
        {
            "origin": origin_stop,
            "destination": dest_stop,
            "trips": trips,
        }
    )

# /api/travel-planner/bus-lines/
@require_GET
def bus_lines(request):
    """
    Return overview of all SL bus lines from PostgreSQL.
    """
    try:
        # Read from bus_stop_sequence table in PostgreSQL
        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT route_id,
                       route_short_name,
                       direction_id,
                       stop_headsign,
                       stop_sequence,
                       stop_id,
                       stop_name
                FROM bus_stop_sequence
                ORDER BY route_short_name, direction_id, stop_sequence
                """
            )
            rows = cur.fetchall()
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print("ERROR reading bus_stop_sequence:", error_detail)
        return JsonResponse(
            {"error": "Failed to read bus stop table"},
            status=500,
        )

    if not rows:
        return JsonResponse({"busLines": []}, status=200)

    lines_map: dict[tuple[str, str], dict] = {}

    for route_id, route_short_name,  direction_id, trip_headsign, stop_sequence, stop_id, stop_name in rows:
        dir_str = str(direction_id)
        key = (route_short_name, dir_str)

        line_entry = lines_map.get(key)
        if not line_entry:
            try:
                dir_int = int(direction_id)
            except (TypeError, ValueError):
                dir_int = 0

            line_entry = {
                "routeId": route_id, # for FavouriteRouteStop.route_id
                "lineName": route_short_name,
                "directionId": dir_int,
                "headsign": trip_headsign,
                "stops": [],
            }
            lines_map[key] = line_entry

        try:
            seq_int = int(stop_sequence)
        except (TypeError, ValueError):
            seq_int = 0

        line_entry["stops"].append(
            {
                "stopSequence": seq_int,
                "stopId": stop_id,
                "stopName": stop_name,
            }
        )

        if not line_entry.get("headsign") and trip_headsign:
            line_entry["headsign"] = trip_headsign

    # Post-process lines
    for key, line_entry in lines_map.items():
        stops = line_entry["stops"]
        stops.sort(key=lambda s: s["stopSequence"])

        if stops:
            line_entry["originStopName"] = stops[0]["stopName"]
            line_entry["destinationStopName"] = stops[-1]["stopName"]
        else:
            line_entry["originStopName"] = None
            line_entry["destinationStopName"] = None

        line_entry["numStops"] = len(stops)

        if not line_entry.get("headsign") and stops:
            line_entry["headsign"] = stops[-1]["stopName"]

    # Get delay stats from bus_data table (non-fatal if it fails)
    stats_rows = []
    try:
        from django.db import connections
        with connections['ml_db'].cursor() as cur: 
            cur.execute(
                """
                SELECT TRIM(line_name) AS line_name,
                       route_direction,
                       MIN(hist_avg_delay) AS avg_hist,
                       AVG(ground_truth) AS avg_gt
                FROM bus_data
                GROUP BY TRIM(line_name), route_direction
                """
            )
            stats_rows = cur.fetchall()
            print(f"Fetched {len(stats_rows)} stats rows")
            if stats_rows:
                print(f"First row: {stats_rows[0]}")
    except Exception as e:
        import traceback
        print("⚠️ ERROR reading bus_data (continuing without delay stats):")
        print(traceback.format_exc())
        # Don't return error - just continue without stats

    stats_map: dict[tuple[str, str], dict] = {}
    for line_name, route_direction, avg_hist, avg_gt in stats_rows:
        stats_map[(str(line_name), str(route_direction))] = {
            "hist": avg_hist,
            "gt": avg_gt,
        }

    print(f"Built stats_map with {len(stats_map)} entries")
    if stats_map:
        print(f"Sample keys: {list(stats_map.keys())[:3]}")

    # Apply stats to each line
    for (route_short_name, dir_str), line_entry in lines_map.items():
        stat = stats_map.get((route_short_name, dir_str))
        if stat:
            line_entry["histAvgDelaySeconds"] = (
                float(stat["hist"]) if stat["hist"] is not None else None
            )
            line_entry["avgGroundTruthSeconds"] = (
                float(stat["gt"]) if stat["gt"] is not None else None
            )
        else:
            line_entry["histAvgDelaySeconds"] = None
            line_entry["avgGroundTruthSeconds"] = None

    # Sort lines
    def line_sort_key(item: tuple[tuple[str, str], dict]):
        (line_name, dir_str), entry = item
        try:
            n = int(line_name)
        except (TypeError, ValueError):
            n = 9999
        return (n, line_name, entry["directionId"])

    sorted_lines = [entry for _, entry in sorted(lines_map.items(), key=line_sort_key)]

    return JsonResponse({"busLines": sorted_lines}, status=200)
