// app/routes/user/api.ts


import {
   STOP_SEARCH_URL,
   FULL_TRIP_SEARCH_URL,
   BUS_LINES_URL,
   FAVORITES_URL,
 } from "~/config/api";

// app/routes/user/api.ts

import type {
    Stop,
    Trip,
    BusLine,
    FavoriteRouteStopItem,
    FavoriteRouteStopPayload,
  } from "./types";
  
  /* ======================================================
     HARD-CODED API URLS (USER SERVICE + TRAVEL PLANNER)
     ====================================================== */
  
  //USER SERVICE (auth + favorites)
  // const USER_API_BASE = "http://127.0.0.1:8000/api/user";
  
  // TRAVEL PLANNER SERVICE


  /* ======================================================
     Stop search
     ====================================================== */
  
  export async function searchStops(q: string): Promise<{ stops: Stop[] }> {
    const url = `${STOP_SEARCH_URL}?q=${encodeURIComponent(q.trim())}`;
    const res = await fetch(url);
  
    if (!res.ok) {
      throw new Error("Stop search failed");
    }
  
    return res.json();
  }
  
  /* ======================================================
     Trip search
     ====================================================== */
  
  export async function fetchTrips(
    origin: string,
    destination: string,
    dateYYYYMMDD: string,
    timeHHMM: string
  ): Promise<{ origin: Stop | null; destination: Stop | null; trips: Trip[] }> {
    const url =
      `${FULL_TRIP_SEARCH_URL}?origin=${encodeURIComponent(origin.trim())}` +
      `&destination=${encodeURIComponent(destination.trim())}` +
      `&date=${encodeURIComponent(dateYYYYMMDD)}` +
      `&time=${encodeURIComponent(timeHHMM)}`;
  
    const res = await fetch(url);
  
    if (!res.ok) {
      const data = await res.json().catch(() => null);
      throw new Error(data?.error || "Failed to load trips");
    }
  
    return res.json();
  }
  
  /* ======================================================
     Bus lines
     ====================================================== */
  
  export async function fetchBusLines(): Promise<{ busLines: BusLine[] }> {
    const res = await fetch(BUS_LINES_URL);
  
    if (!res.ok) {
      throw new Error("Failed to load bus lines");
    }
  
    return res.json();
  }
  
  /* ======================================================
     Favorites (JWT-protected, USER SERVICE)
     ====================================================== */
  
  export async function fetchFavorites(
    token: string
  ): Promise<FavoriteRouteStopItem[]> {
    const res = await fetch(FAVORITES_URL, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  
    if (!res.ok) {
      throw new Error("Failed to load favorites");
    }
  
    return res.json();
  }
  
  export async function createFavorite(
    token: string,
    payload: FavoriteRouteStopPayload
  ): Promise<FavoriteRouteStopItem> {
    const res = await fetch(FAVORITES_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
    });
  
    if (!res.ok) {
      const data = await res.json().catch(() => null);
      throw new Error(data?.error || "Failed to create favorite");
    }
  
    return res.json();
  }
  
  export async function deleteFavorite(
    token: string,
    id: number
  ): Promise<void> {
    const res = await fetch(`${FAVORITES_URL}${id}/`, {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  
    if (!res.ok) {
      throw new Error("Failed to delete favorite");
    }
  }
  