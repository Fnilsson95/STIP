// app/routes/user/components/TripResults.tsx
import type { Trip } from "../types";
import TripCard from "./TripCard";

export function TripResults({ trips }: { trips: Trip[] }) {
  if (!trips?.length) return null;

  return (
    <div className="mt-6">
      {trips.map((t, idx) => (
        <TripCard key={idx} trip={t} />
      ))}
    </div>
  );
}
