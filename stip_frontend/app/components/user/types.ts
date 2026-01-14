// app/routes/user/types.ts

export type Stop = {
  extId: string;
  name: string;
};

export type TripLeg = {
  type: string | null;
  mode: string | null; // "bus" | "walk"
  originName: string | null;
  destinationName: string | null;
  originTime: string | null;
  originDate: string | null;
  destinationTime: string | null;
  destinationDate: string | null;

  lineName: string | null;
  lineId: string | null;

  // legacy / debug
  groundTruthDelay: number | null;
  histAvgDelaySeconds: number | null;

  // ML fields (per-leg)
  mlIsLate: number | null; // 0/1
  mlConfidenceScore: string | null; // e.g. "17.93%"
  mlPredictedDelaySeconds: number | null; // regression seconds
};

export type Trip = {
  originName: string | null;
  destinationName: string | null;
  originTime: string | null;
  destinationTime: string | null;

  totalDurationMinutes: number | null;
  numStops: number | null;

  // some APIs also include “main line”
  lineName: string | null;
  lineId: string | null;

  originDate: string | null;
  destinationDate: string | null;

  // legacy / debug
  histAvgDelaySeconds: number | null;
  groundTruthDelay: number | null;

  // optional ML at trip-level (usually you use legs)
  mlIsLate: number | null;
  mlConfidenceScore: string | null;
  mlPredictedDelaySeconds: number | null;

  legs?: TripLeg[];
};

export type BusStop = {
  stopSequence: number;
  stopId: string;
  stopName: string;
};

export type BusLine = {
  routeId: string;
  routeLongName: string | null;
  lineName: string;
  directionId: number;
  headsign: string | null;

  originStopName: string | null;
  destinationStopName: string | null;
  numStops: number;

  histAvgDelaySeconds: number | null;
  avgGroundTruthSeconds: number | null;

  stops: BusStop[];
};

export type FavoriteRouteStopItem = {
  id: number;
  user?: number;

  stop_id: number;
  stop_name: string;

  route_id: string;
  route_short_name: string;
  route_long_name: string;

  direction_id: number;
  direction_name: string;

  window_start: string; // HH:MM:SS
  window_end: string; // HH:MM:SS
  days_of_week: string[]; // ["MON", ...]
};

export type FavoriteRouteStopPayload = {
  stop_id: number;
  stop_name: string;

  route_id: string;
  route_short_name: string;
  route_long_name: string;

  direction_id: number;
  direction_name: string;

  window_start: string;
  window_end: string;
  days_of_week: string[];
};
