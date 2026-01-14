import { decideLegDelayLabel } from "../utils";
import type { TripLeg } from "../types";

export function TripLegList({ legs }: { legs: TripLeg[] }) {
  if (!legs?.length) return null;

  return (
    <div className="mt-4 space-y-2">
      <p className="text-sm font-medium text-gray-700">Steps</p>

      <ol className="text-sm pl-5 space-y-2">
        {legs.map((leg, index) => {
          const isBus = leg.mode === "bus" && !!leg.lineName;
          const isWalk = leg.mode === "walk";

          const labelPrefix = isBus
            ? `Bus ${leg.lineName}`
            : isWalk
            ? "Walk"
            : "Step";

          // Only compute delay for BUS
          const decision = isBus ? decideLegDelayLabel(leg) : null;

          return (
            <li key={`${leg.mode}-${index}`}>
              <div>
                <strong>{labelPrefix}:</strong>{" "}
                {leg.originName} → {leg.destinationName}
              </div>

              <div>
                {leg.originTime} → {leg.destinationTime}
              </div>

              {/*  ABSOLUTELY NO delay for walking */}
              {decision && (
                <div className={`mt-1 ${decision.colorClass}`}>
                  {decision.text}
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
