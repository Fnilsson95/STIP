// app/routes/user/components/FavoriteTripSearches.tsx
import type { FavoriteRouteStopItem } from "../types";
import { parseTripSearchLabel } from "../utils";

type Props = {
  favorites: FavoriteRouteStopItem[];
  loading: boolean;
  error: string | null;

  onSearchFavorite: (origin: string, destination: string) => void;
  onDeleteFavorite: (fav: FavoriteRouteStopItem) => void;

  canSaveCurrent: boolean;
  isCurrentSaved: boolean;
  onToggleSaveCurrent: () => void;
};

export function FavoriteTripSearches({
  favorites,
  loading,
  error,
  onSearchFavorite,
  onDeleteFavorite,
  canSaveCurrent,
  isCurrentSaved,
  onToggleSaveCurrent,
}: Props) {
  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-5 mb-6">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-lg font-bold text-gray-900">Saved trip searches</h2>

        <button
          type="button"
          onClick={onToggleSaveCurrent}
          disabled={!canSaveCurrent}
          className={`px-3 py-2 rounded-lg text-sm font-semibold border transition ${
            !canSaveCurrent
              ? "opacity-50 cursor-not-allowed bg-gray-50 text-gray-400 border-gray-200"
              : isCurrentSaved
              ? "bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-100"
              : "bg-white text-gray-700 border-gray-200 hover:bg-gray-50"
          }`}
        >
          {isCurrentSaved ? "★ Saved" : "☆ Save current"}
        </button>
      </div>

      {loading && <p className="text-sm text-gray-500 mt-3">Loading…</p>}
      {error && <p className="text-sm text-red-600 mt-3">{error}</p>}

      {!loading && !error && favorites.length === 0 && (
        <p className="text-sm text-gray-500 mt-3">
          No saved trip searches yet.
        </p>
      )}

      {favorites.length > 0 && (
        <ul className="mt-3 space-y-2">
          {favorites.map((fav) => {
            const label = fav.route_long_name || fav.stop_name;
            const parsed = parseTripSearchLabel(label);

            return (
              <li
                key={fav.id}
                className="flex items-center justify-between gap-2 rounded-xl border border-gray-200 px-3 py-2"
              >
                <div className="min-w-0">
                  <div className="text-sm font-semibold text-gray-900 truncate">
                    {label}
                  </div>
                  {fav.route_short_name ? (
                    <div className="text-xs text-gray-500">
                      Line {fav.route_short_name}
                    </div>
                  ) : null}
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  <button
                    type="button"
                    disabled={!parsed}
                    onClick={() => parsed && onSearchFavorite(parsed.origin, parsed.destination)}
                    className="px-3 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold disabled:opacity-50"
                  >
                    Choose Trip
                  </button>

                  <button
                    type="button"
                    onClick={() => onDeleteFavorite(fav)}
                    className="px-3 py-2 rounded-lg bg-gray-100 hover:bg-gray-200 text-gray-800 text-sm font-semibold"
                    aria-label="Remove favorite"
                  >
                    ✕
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
