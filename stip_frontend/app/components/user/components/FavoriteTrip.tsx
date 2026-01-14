import type { FavoriteRouteStopItem } from "../types";

export function FavoriteTrips({
  favorites,
  loading,
  reuse,
  remove,
}: {
  favorites: FavoriteRouteStopItem[];
  loading: boolean;
  reuse: (f: FavoriteRouteStopItem) => void;
  remove: (id: number) => void;
}) {
  if (loading) return null;
  if (!favorites.length) return null;

  return (
    <div className="mt-6">
      <h3 className="font-semibold text-gray-700 mb-2">Saved trips</h3>
      <ul className="space-y-2">
        {favorites.map((f) => (
          <li
            key={f.id}
            className="flex justify-between items-center bg-white rounded-lg px-3 py-2 border"
          >
            <button
              onClick={() => reuse(f)}
              className="text-blue-600 font-medium"
            >
              {f.route_long_name}
            </button>
            <button
              onClick={() => remove(f.id)}
              className="text-gray-400 hover:text-red-600"
            >
              ✕
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
