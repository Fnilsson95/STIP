// app/routes/user/components/TripCard.tsx
import type { Trip } from "../types";
import { cleanStopName, formatTime, decideLegDelayLabel } from "../utils";

export default function TripCard({ trip }: { trip: Trip }) {
  const uniqueLines = Array.from(
    new Set(
      (trip.legs ?? [])
        .filter((l) => l.lineName)
        .map((l) => l.lineName!.trim())
    )
  );

  return (
    <div className="bg-white rounded-2xl p-4 sm:p-5 shadow-sm border border-gray-200 mb-6">
      {/* ===== Header ===== */}
      <div className="flex flex-col gap-3">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          {/* Left: times + tags */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xl sm:text-2xl font-bold text-gray-900">
              {formatTime(trip.originTime)}
            </span>
            <span className="text-gray-400 text-lg sm:text-xl font-semibold">→</span>
            <span className="text-xl sm:text-2xl font-bold text-gray-900">
              {formatTime(trip.destinationTime)}
            </span>

            <div className="flex flex-wrap items-center gap-2 ml-1">
              {uniqueLines.map((ln) => (
                <span
                  key={ln}
                  className="px-2 py-1 bg-blue-100 text-blue-700 text-xs sm:text-sm font-bold rounded-md"
                >
                  {ln}
                </span>
              ))}
            </div>
          </div>

          {/* Right: duration / stops */}
          <div className="flex flex-wrap items-center gap-2">
            {trip.totalDurationMinutes != null && (
              <span className="px-3 py-1 bg-blue-100 text-blue-700 text-sm sm:text-base font-bold rounded-lg">
                {trip.totalDurationMinutes} min
              </span>
            )}

          </div>
        </div>
      </div>

      {/* ===== Legs ===== */}
      {trip.legs?.length ? (
        <div className="mt-5 space-y-7">
          {trip.legs.map((leg, i) => {
            const start = cleanStopName(leg.originName);
            const end = cleanStopName(leg.destinationName);

            const isBus = leg.mode === "bus";
            const isWalk = leg.mode === "walk";

            const decision = decideLegDelayLabel(leg);

            return (
              <div key={i} className="min-w-0">
                {/* Label */}
                <p className="text-base sm:text-lg font-bold text-black">
                  {isBus ? `Take bus ${leg.lineName}` : "Walk"}
                </p>

                <div className="mt-3">
                  {/* ===== Route row ===== */}
                  <div className="grid grid-cols-[minmax(0,0.8fr)_minmax(100px,2fr)_minmax(0,0.8fr)] lg:grid-cols-[minmax(0,0.4fr)_1fr_minmax(0,0.4fr)] gap-1 sm:gap-2 lg:gap-4 items-start mb-12">
                    {/* Left */}
                    <div className="min-w-0 text-right">
                      <div className="text-blue-700 font-bold text-sm sm:text-base lg:text-xl">
                        {formatTime(leg.originTime)}
                      </div>
                    </div>

                    {/* Middle line */}
                    <div className="relative w-full h-5 sm:h-6 flex items-center">
                      {/* line */}
                      <div
                        className={`absolute left-0 right-0 top-1/2 -translate-y-1/2 ${isWalk
                          ? "border-t-2 border-dashed border-gray-400"
                          : "h-1 bg-blue-400"
                          }`}
                      />

                      {/* Origin Dot & Name */}
                      <div className="absolute left-0 top-1/2 -translate-y-1/2 flex flex-col items-center overflow-visible">
                        <div
                          className={`w-3.5 h-3.5 rounded-full shrink-0 ${isWalk ? "bg-gray-500" : "bg-blue-600"
                            }`}
                        />
                        <div className="absolute top-5 w-32 sm:w-48 lg:w-64 text-center">
                          <span className="block text-blue-700 font-semibold text-xs sm:text-sm lg:text-base leading-tight">
                            {start}
                          </span>
                        </div>
                      </div>

                      {/* Destination Dot & Name */}
                      <div className="absolute right-0 top-1/2 -translate-y-1/2 flex flex-col items-center overflow-visible">
                        <div
                          className={`w-3.5 h-3.5 rounded-full shrink-0 ${isWalk ? "bg-gray-500" : "bg-blue-600"
                            }`}
                        />
                        <div className="absolute top-5 w-32 sm:w-48 lg:w-64 text-center">
                          <span className="block text-blue-700 font-semibold text-xs sm:text-sm lg:text-base leading-tight">
                            {end}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* Right */}
                    <div className="min-w-0 text-left">
                      <div className="text-blue-700 font-bold text-sm sm:text-base lg:text-xl">
                        {formatTime(leg.destinationTime)}
                      </div>
                    </div>
                  </div>

                  {/* ===== Prediction (bus only handled in utils) ===== */}
                  <p className={`mt-2 text-base sm:text-lg ${decision.colorClass}`}>
                    {decision.text}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      ) : null}
    </div>
  );
}

