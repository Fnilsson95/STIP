"""
This script is for calculating the final delay for each trip-stop-combination, utilizing both
static and real-time data. 

Because only departures that are actually late appear in the real-time TripUpdates, we cannot just 
use this data since it would give the impressions that all buses are late, always. That is why we
join the real-time and static data, and if departures from the static data appear in the TripUpdates
their delay is updated, else it will remain at zero.

These updates happen continuosuly until a delay for for each trip-stop combination no longer appears
in the real-time updates, meaning that the bus has departed, resulting in the final delay = last update.

Disclaimer: Parts of this script were written with the help of LLMs, specifically PB-file stuff.
"""

import os
import csv
from pathlib import Path
import re
from datetime import datetime, timedelta
from google.transit import gtfs_realtime_pb2

BASE_DIR = Path(__file__).resolve().parent

# Helper: parse PB file timestamp from filename
# Format: sl-tripupdates-2024-01-01T00-00-10Z.pb
PB_REGEX = re.compile(r".*-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})Z\.pb")

def parse_pb_timestamp(filename):
    m = PB_REGEX.match(filename)
    if not m:
        return None
    return datetime.strptime(m.group(1), "%Y-%m-%dT%H-%M-%S")


# Load CSV into memory and build lookup structures
def load_trip_csv(csv_path):
    print(f"Loading CSV: {csv_path}")
    rows = []
    trips = {}  # trip_id -> list of stops (stop_id, arrival_time)

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

            trip_id = row["trip_id"]
            stop_id = row["stop_id"]
            arrival_time = row["arrival_time"]

            if trip_id not in trips:
                trips[trip_id] = []

            trips[trip_id].append((stop_id, arrival_time))

    print(f"Loaded {len(rows):,} rows and {len(trips):,} unique trips from CSV.")

    return rows, trips

# Convert HH:MM:SS to seconds from midnight
def time_to_seconds(hhmmss):
    h, m, s = map(int, hhmmss.split(":"))
    return h * 3600 + m * 60 + s

# Build dictionary of trip start times
def compute_trip_start_times(trips, service_date):
    print("Computing trip start times...")
    trip_start = {}
    date_base = datetime.strptime(service_date, "%Y-%m-%d")

    for trip_id, stops in trips.items():
        earliest_arrival = min(time_to_seconds(a) for (_, a) in stops)
        trip_start[trip_id] = date_base + timedelta(seconds=earliest_arrival)

    print(f"Computed start times for {len(trip_start):,} trips.")
    return trip_start

def scan_pb_files(pb_root, rows, trips, trip_start):
    print(f"Scanning PB files under: {pb_root}")

    if not pb_root.exists():
        print(f"WARNING: PB directory not found: {pb_root}")
        return {}

    latest_delay = {}

    # Flatten all PB file paths
    pb_files = []
    for dirpath, _, filenames in os.walk(pb_root):
        for fn in filenames:
            if fn.endswith(".pb"):
                ts = parse_pb_timestamp(fn)
                if ts:
                    pb_files.append((ts, os.path.join(dirpath, fn)))

    pb_files.sort(key=lambda x: x[0])

    print(f"Found {len(pb_files):,} PB update files.")

    if not pb_files:
        print("WARNING: No PB files found in directory — skipping delay extraction.")
        return {}

    # Precompute stop lookup
    stop_lookup = {
        trip_id: set(stop_id for (stop_id, _) in stops)
        for trip_id, stops in trips.items()
    }

    for i, (pb_ts, pb_path) in enumerate(pb_files, start=1):

        if i % 100 == 0:
            print(f"  Processed {i:,}/{len(pb_files):,} PB files...")

        # Skip missing files
        if not os.path.exists(pb_path):
            print(f"WARNING: Missing PB file: {pb_path}")
            continue

        # Skip empty/corrupted files
        if os.path.getsize(pb_path) < 20:
            print(f"WARNING: PB file appears empty: {pb_path}")
            continue

        feed = gtfs_realtime_pb2.FeedMessage()
        try:
            with open(pb_path, "rb") as f:
                feed.ParseFromString(f.read())
        except Exception as e:
            print(f"WARNING: Failed to parse PB file {pb_path}: {e}")
            continue

        # Process entities
        for entity in feed.entity:
            if not entity.HasField("trip_update"):
                continue

            tu = entity.trip_update
            trip_id = tu.trip.trip_id

            # Skip trips not in our CSV
            if trip_id not in trip_start:
                continue

            # Skip PB files before trip start
            if pb_ts < trip_start[trip_id]:
                continue

            # Process stop_time_updates
            for stu in tu.stop_time_update:
                if not stu.stop_id:
                    continue

                stop_id = stu.stop_id

                if stop_id not in stop_lookup[trip_id]:
                    continue
                
                 # Extract delay
                delay = 0 # default
                if stu.departure and stu.departure.delay:
                    delay = stu.departure.delay
                elif stu.arrival and stu.arrival.delay:
                    delay = stu.arrival.delay

                latest_delay[(trip_id, stop_id)] = delay

    print("Finished scanning PB files.")
    print(f"Collected delays for {len(latest_delay):,} (trip_id, stop_id) pairs.")

    return latest_delay


# Write output CSV with final_delay column
def write_output(csv_path, output_path, rows, latest_delay):
    print(f"Writing output CSV to: {output_path}")

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames + ["final_delay"]

        with open(output_path, "w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=fieldnames)
            writer.writeheader()

            for row in rows:
                key = (row["trip_id"], row["stop_id"])
                row["final_delay"] = latest_delay.get(key, 0)
                writer.writerow(row)

    print("Output CSV written successfully.")



# Build paths from date
def build_paths_from_date(service_date):
    """
    Given a date string like '2025-01-01', construct all necessary paths.
    """
    # Parse the date to extract year, month, day
    dt = datetime.strptime(service_date, "%Y-%m-%d")
    year = dt.strftime("%Y")
    month = dt.strftime("%m")
    day = dt.strftime("%d")

    data_dir = BASE_DIR.parent

        # Construct paths
    csv_file = data_dir / f"output/bus_data_cleaned_{service_date}.csv"
    pb_root = data_dir / f"raw/TripUpdates/sl/TripUpdates/{year}/{month}/{day}"
    output_csv = data_dir / f"output/bus_data_with_delays_{service_date}.csv"
    
    return csv_file, pb_root, output_csv



# Main
def main(service_date):
    print("Starting GTFS-RT final delay extraction...\n")
    
    # Build all paths from the date
    csv_file, pb_root, output_csv = build_paths_from_date(service_date)
    
    print(f"Input CSV: {csv_file}")
    print(f"PB Root: {pb_root}")
    print(f"Output CSV: {output_csv}\n")

    rows, trips = load_trip_csv(csv_file)
    trip_start = compute_trip_start_times(trips, service_date)
    latest_delay = scan_pb_files(pb_root, rows, trips, trip_start)
    write_output(csv_file, output_csv, rows, latest_delay)

    print("\nDone. Final delays extraction complete.")
    print(f"Output saved to: {output_csv}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("service_date", help="Date of service, e.g. 2025-01-01")
    args = parser.parse_args()

    main(args.service_date)