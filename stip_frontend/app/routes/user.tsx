// app/routes/user.tsx
import { Navigate } from "react-router-dom";
import { useAuth } from "~/auth/AuthContext";
import { useEffect, useMemo, useState } from "react";

import type {
  Trip,
  Stop,
  BusLine,
  FavoriteRouteStopItem,
  FavoriteRouteStopPayload,
} from "../components/user/types";

import {
  fetchTrips,
  fetchBusLines,
  fetchFavorites,
  createFavorite,
  deleteFavorite,
} from "../components/user/api";

import {
  addMinutesToTimeOnly,
  buildTripSearchLabel,
  chooseBestBusLineForTripSearch,
  dayCodeFromDate,
  formatDateForApi,
  formatHHMMSS,
  formatTimeForApi,
} from "../components/user/utils";

import { TripSearchForm } from "../components/user/components/TripSearchForm";
import { MatchedStops } from "../components/user/components/MatchedStops";
import { TripResults } from "../components/user/components/TripResults";
import { BusLinesTable } from "../components/user/components/BusLinesTable";
import { LoadingScreen } from "../components/user/components/LoadingScreen";
import { FavoriteTripSearches } from "../components/user/components/FavoriteTripSearches";

export default function UserPage() {
  const auth = useAuth();
  const token = auth?.token ?? null;
  const isHydrated = auth?.isHydrated ?? false;

  // form state
  const [origin, setOrigin] = useState("");
  const [destination, setDestination] = useState("");
  const [time, setTime] = useState<Date>(new Date());

  // loading/errors
  const [error, setError] = useState<string | null>(null);
  const [loadingTrips, setLoadingTrips] = useState(false);

  // results
  const [trips, setTrips] = useState<Trip[]>([]);
  const [matchedOrigin, setMatchedOrigin] = useState<Stop | null>(null);
  const [matchedDestination, setMatchedDestination] = useState<Stop | null>(null);

  // bus lines table
  const [busLines, setBusLines] = useState<BusLine[]>([]);
  const [busLinesError, setBusLinesError] = useState<string | null>(null);
  const [expandedLineKey, setExpandedLineKey] = useState<string | null>(null);

  // favorites
  const [favorites, setFavorites] = useState<FavoriteRouteStopItem[]>([]);
  const [favLoading, setFavLoading] = useState(false);
  const [favError, setFavError] = useState<string | null>(null);

  useEffect(() => {
    fetchBusLines()
      .then((data) => setBusLines(data.busLines ?? []))
      .catch((err: any) => setBusLinesError(err.message ?? "Failed to load bus lines"));
  }, []);

  useEffect(() => {
    if (!token) return;

    setFavLoading(true);
    setFavError(null);

    fetchFavorites(token)
      .then((list) => setFavorites(list))
      .catch((err: any) => setFavError(err.message ?? "Failed to load favorites"))
      .finally(() => setFavLoading(false));
  }, [token]);

  async function handleSearch(
    e?: React.FormEvent<HTMLFormElement>,
    override?: { origin: string; destination: string }
  ) {
    e?.preventDefault();
    setError(null);

    const searchOrigin = override?.origin ?? origin;
    const searchDestination = override?.destination ?? destination;

    if (!searchOrigin.trim() || !searchDestination.trim()) {
      setError("Please enter both origin and destination stops.");
      return;
    }

    setLoadingTrips(true);
    try {
      const date = formatDateForApi(time);
      const hhmm = formatTimeForApi(time);

      const data = await fetchTrips(searchOrigin, searchDestination, date, hhmm);
      setMatchedOrigin(data.origin ?? null);
      setMatchedDestination(data.destination ?? null);
      setTrips(data.trips ?? []);
    } catch (err: any) {
      setError(err.message ?? "Failed to load trips.");
      setMatchedOrigin(null);
      setMatchedDestination(null);
      setTrips([]);
    } finally {
      setLoadingTrips(false);
    }
  }

  function toggleBusLine(line: BusLine) {
    const key = `${line.lineName}-${line.directionId}`;
    setExpandedLineKey((prev) => (prev === key ? null : key));
  }

  // ----- favorites logic -----

  const currentLabel = useMemo(() => {
    if (!matchedOrigin || !matchedDestination) return null;
    return buildTripSearchLabel(matchedOrigin.name, matchedDestination.name);
  }, [matchedOrigin, matchedDestination]);

  const currentFav = useMemo(() => {
    if (!currentLabel) return null;
    const lower = currentLabel.toLowerCase();
    return favorites.find((f) => String(f.route_long_name || "").toLowerCase() === lower) ?? null;
  }, [favorites, currentLabel]);

  const canSaveCurrent = !!token && !!matchedOrigin && !!matchedDestination && trips.length > 0;

  function searchFavorite(originName: string, destinationName: string) {
    setOrigin(originName);
    setDestination(destinationName);

    void handleSearch(undefined, {
      origin: originName,
      destination: destinationName,
    });
  }

  async function toggleSaveCurrent() {
  if (!canSaveCurrent) return;
  
  if (currentFav) {
    // Delete existing favorite
    await deleteFavorite(token!, currentFav.id);
    setFavorites((prev) => prev.filter((x) => x.id !== currentFav.id));
  } else {
    // Create new favorite
    const bestTrip = trips.find((t) => t.lineName) ?? trips[0];
    const originName = matchedOrigin!.name;
    const destName = matchedDestination!.name;

    // Time window
    const windowStartTime = new Date(time);
    windowStartTime.setMinutes(time.getMinutes() - 15);
    const windowEndTime = new Date(time);
    windowEndTime.setMinutes(time.getMinutes() + 60);

    const window_start = formatHHMMSS(windowStartTime);
    const window_end = formatHHMMSS(windowEndTime);
    const days_of_week = [dayCodeFromDate(time)];

    // Resolve from busLines
    const resolved = chooseBestBusLineForTripSearch(busLines, bestTrip, originName, destName);

    let stop_id = 0;
    let stop_name = originName;

    if (resolved.line && typeof resolved.originIdx === "number" && resolved.originIdx >= 0) {
      const originStop = resolved.line.stops[resolved.originIdx];
      if (originStop) {
        stop_id = Number(originStop.stopId) || 0;
        stop_name = originStop.stopName || originName;
      }
    }

    const route_long_name = buildTripSearchLabel(originName, destName);

    const payload: FavoriteRouteStopPayload = {
      stop_id,
      stop_name,
      route_id: String(resolved.line?.routeId ?? bestTrip?.lineId ?? ""),
      route_short_name: String(resolved.line?.lineName ?? bestTrip?.lineName ?? ""),
      route_long_name,
      direction_id: Number(resolved.line?.directionId ?? 0),
      direction_name: String(resolved.line?.headsign ?? ""),
      window_start,
      window_end,
      days_of_week,
    };

    const newFav = await createFavorite(token!, payload);
    setFavorites((prev) => [...prev, newFav]);
  }
}

  if (!isHydrated) return <LoadingScreen />;
  if (!token) return <Navigate to="/login" replace />;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-slate-50 to-blue-100 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6">
        <h1 className="text-2xl font-bold text-blue-600 mb-2">Trip Planner</h1>
        <p className="text-gray-500 mb-8">Plan your journey with real-time delay predictions</p>

        <TripSearchForm
          origin={origin}
          destination={destination}
          setOrigin={setOrigin}
          setDestination={setDestination}
          time={time}
          setTime={setTime}
          loading={loadingTrips}
          error={error}
          onSubmit={handleSearch}
        />

        <FavoriteTripSearches
          favorites={favorites}
          loading={favLoading}
          error={favError}
          onSearchFavorite={searchFavorite}
          onDeleteFavorite={(fav) =>
            deleteFavorite(token, fav.id).then(() =>
              setFavorites((prev) => prev.filter((x) => x.id !== fav.id))
            )
          }
          canSaveCurrent={canSaveCurrent}
          isCurrentSaved={!!currentFav}
          onToggleSaveCurrent={toggleSaveCurrent}
        />

        <MatchedStops
          origin={origin}
          destination={destination}
          matchedOrigin={matchedOrigin}
          matchedDestination={matchedDestination}
        />

        <TripResults trips={trips} />

        <BusLinesTable
          busLines={busLines}
          busLinesError={busLinesError}
          expandedLineKey={expandedLineKey}
          toggleBusLine={toggleBusLine}
        />
      </div>
    </div>
  );
}
