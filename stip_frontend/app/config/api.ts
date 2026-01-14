const USER_API_BASE = import.meta.env.VITE_USER_API_URL;
const TRAVEL_API_BASE = import.meta.env.VITE_TRAVEL_API_URL;
const ML_API_BASE = import.meta.env.VITE_ML_API_URL;

// Service roots
export const USER_API_URL = `${USER_API_BASE}/api/user`;
export const TRAVEL_API_URL = `${TRAVEL_API_BASE}/api/travel-planner`;
export const ML_API_URL = `${ML_API_BASE}/api/ml`;

// Travel planner endpoints
export const STOP_SEARCH_URL = `${TRAVEL_API_URL}/stops/search/`;
export const FULL_TRIP_SEARCH_URL = `${TRAVEL_API_URL}/full-trip/search/`;
export const BUS_LINES_URL = `${TRAVEL_API_URL}/bus-lines/`;

// User service endpoints
export const FAVORITES_URL = `${USER_API_URL}/favorites/`; // FavoriteRouteStop
export const STOP_FAVORITES_URL = `${USER_API_URL}/stop-favorites/`; // FavoriteStop
export const TRIP_FAVORITES_URL = `${USER_API_URL}/trip-favorites/`; // FavoriteTripSearch