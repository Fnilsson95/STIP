import { useEffect, useState } from "react";
import { FAVORITES_URL } from "~/config/api";
import type { FavoriteRouteStopItem } from "../types";

export function useFavorites(tripSearch: any) {
  const [favorites, setFavorites] = useState<FavoriteRouteStopItem[]>([]);
  const [loading, setLoading] = useState(false);

  async function load() {
    setLoading(true);
    const res = await fetch(FAVORITES_URL, { credentials: "include" });
    const data = await res.json();
    setFavorites(data ?? []);
    setLoading(false);
  }

  async function saveCurrent() {
    if (!tripSearch.matchedOrigin || !tripSearch.matchedDestination) return;
    await fetch(FAVORITES_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        label: `${tripSearch.matchedOrigin.name} → ${tripSearch.matchedDestination.name}`,
      }),
    });
    load();
  }

  async function remove(id: number) {
    await fetch(`${FAVORITES_URL}${id}/`, { method: "DELETE" });
    setFavorites((f) => f.filter((x) => x.id !== id));
  }

  useEffect(() => {
    load();
  }, []);

  return {
    favorites,
    loading,
    saveCurrent,
    remove,
    reuse: (fav: FavoriteRouteStopItem) => {
      tripSearch.form.setOrigin(fav.origin);
      tripSearch.form.setDestination(fav.destination);
      tripSearch.form.onSubmit();
    },
  };
}
