// app/routes/user/utils.ts
import type { BusLine, BusStop, Trip, TripLeg } from "./types";

/** "21:20:00" -> "21:20" */
export function formatTime(t: string | null) {
  if (!t) return "";
  return t.slice(0, 5);
}

/** Removes " (Stockholm kn)" etc. */
export function cleanStopName(name: string | null) {
  if (!name) return "";
  return name.split(" (")[0].trim();
}

/** 97 -> "1 min 37 sec", 35 -> "35 sec" */
export function formatSeconds(seconds: number): string {
  const total = Math.max(0, Math.round(seconds));
  const m = Math.floor(total / 60);
  const s = total % 60;
  if (m <= 0) return `${s} sec`;
  return `${m} min ${s} sec`;
}

/** Parse "17.93735694885254%" -> 17.937... */
export function parsePercentString(p: string | null): number | null {
  if (!p) return null;
  const n = parseFloat(String(p).trim().replace("%", ""));
  return Number.isFinite(n) ? n : null;
}

/**
 * Logistic confidence adjustment:
 * If raw prob is 17%, logical confidence = max(p, 100-p)
 */
export function logicalConfidence(rawPct: number): number {
  const x = Math.max(0, Math.min(100, rawPct));
  return x >= 50 ? x : 100 - x;
}

/**
 * Hybrid ML decision (BUS ONLY)
 * WALK LEGS ARE EXPLICITLY IGNORED
 */
export function decideLegDelayLabel(
  leg: TripLeg
): {
  text: string;
  colorClass: string;
} {
  if (leg.mode === "walk") {
    return { text: "", colorClass: "" };
  }

  // Only buses beyond this point
  if (leg.mode !== "bus" || !leg.lineName) {
    return { text: "", colorClass: "" };
  }

  const rawDelay = leg.mlPredictedDelaySeconds;
  let delay = rawDelay == null ? null : Math.round(rawDelay);

  // Treat early as on-time
  if (delay != null && delay < 0) delay = 0;

  const logisticLate = leg.mlIsLate === 1;
  const rawConf = parsePercentString(leg.mlConfidenceScore);
  const conf = rawConf == null ? null : logicalConfidence(rawConf);

  // Rule 1: regression very confident
  if (delay != null && delay > 45) {
    return {
      text: `${formatSeconds(delay)} late`,
      colorClass: "text-red-600 font-semibold",
    };
  }

  // Rule 2: logistic confident
  if (conf != null && conf >= 60) {
    if (!logisticLate) {
      return {
        text: "On time",
        colorClass: "text-green-600 font-semibold",
      };
    }
    return {
      text: `${formatSeconds(delay ?? 0)} late`,
      colorClass: "text-red-600 font-semibold",
    };
  }

  // Rule 3: regression moderate confidence
  if (delay != null && delay > 30) {
    return {
      text: `${formatSeconds(delay)} late`,
      colorClass: "text-red-600 font-semibold",
    };
  }

  // Fallback
  if (!logisticLate) {
    return {
      text: "On time",
      colorClass: "text-green-600 font-semibold",
    };
  }

  return {
    text: `${formatSeconds(delay ?? 0)} late`,
    colorClass: "text-red-600 font-semibold",
  };
}

/* ---------------- Favorites helpers ---------------- */

const DAY_CODES = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] as const;
export function dayCodeFromDate(d: Date): string {
  return DAY_CODES[d.getDay()];
}

function pad2(n: number) {
  return String(n).padStart(2, "0");
}

export function formatDateForApi(d: Date): string {
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
}

export function formatTimeForApi(d: Date): string {
  return `${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}

export function addMinutesToTimeOnly(base: Date, minutesDelta: number): Date {
  const d = new Date(base);
  d.setMinutes(d.getMinutes() + minutesDelta);
  return d;
}

export function formatHHMMSS(d: Date): string {
  return `${pad2(d.getHours())}:${pad2(d.getMinutes())}:00`;
}

export function buildTripSearchLabel(originName: string, destName: string): string {
  return `${originName} → ${destName}`;
}

export function parseTripSearchLabel(
  label: string
): { origin: string; destination: string } | null {
  if (!label.includes("→")) return null;
  const parts = label.split("→").map((p) => p.trim());
  if (parts.length < 2) return null;
  return { origin: parts[0], destination: parts.slice(1).join(" → ") };
}

/* ---- Bus-line helpers ---- */

function normalizeStopName(s: string | null | undefined): string {
  return cleanStopName(s ?? "").toLowerCase();
}

function stopNameMatches(a: string, b: string): boolean {
  if (!a || !b) return false;
  return a === b || a.startsWith(b) || b.startsWith(a) || a.includes(b);
}

function findStopIndex(stops: BusStop[], targetName: string): number {
  const target = normalizeStopName(targetName);
  return stops.findIndex((s) =>
    stopNameMatches(normalizeStopName(s.stopName), target)
  );
}

export function chooseBestBusLineForTripSearch(
  busLines: BusLine[],
  trip: Trip | undefined,
  originName: string,
  destName: string
): { line?: BusLine; originIdx?: number } {
  if (!trip?.lineName) return {};
  const lineNameNorm = normalizeStopName(trip.lineName);

  const candidates = busLines.filter(
    (l) => normalizeStopName(l.lineName) === lineNameNorm
  );
  if (!candidates.length) return {};

  for (const l of candidates) {
    const oIdx = findStopIndex(l.stops, originName);
    const dIdx = findStopIndex(l.stops, destName);
    if (oIdx >= 0 && dIdx >= 0 && oIdx < dIdx) {
      return { line: l, originIdx: oIdx };
    }
  }

  for (const l of candidates) {
    const oIdx = findStopIndex(l.stops, originName);
    if (oIdx >= 0) return { line: l, originIdx: oIdx };
  }

  return { line: candidates[0] };
}
