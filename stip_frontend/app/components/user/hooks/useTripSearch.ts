import { useState } from "react";
import { fetchTrips } from "../api";
import type { Trip, Stop } from "../types";

export function useTripSearch() {
  const [origin, setOrigin] = useState("");
  const [destination, setDestination] = useState("");
  const [time, setTime] = useState<Date>(new Date());

  const [trips, setTrips] = useState<Trip[]>([]);
  const [matchedOrigin, setMatchedOrigin] = useState<Stop | null>(null);
  const [matchedDestination, setMatchedDestination] = useState<Stop | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function search() {
    setError(null);
    setLoading(true);
    try {
      const data = await fetchTrips(origin, destination, time);
      setTrips(data.trips ?? []);
      setMatchedOrigin(data.origin ?? null);
      setMatchedDestination(data.destination ?? null);
    } catch (e: any) {
      setError(e.message);
      setTrips([]);
    } finally {
      setLoading(false);
    }
  }

  return {
    origin,
    destination,
    matchedOrigin,
    matchedDestination,
    trips,
    loading,
    error,
    time,

    form: {
      origin,
      destination,
      time,
      loading,
      error,
      setOrigin,
      setDestination,
      setTime,
      onSubmit: search,
    },
  };
}
