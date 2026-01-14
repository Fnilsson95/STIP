import type { BusLine } from "../types";
import { formatSeconds } from "../utils";

export function BusLinesTable({  
  busLines,
  busLinesError,
  expandedLineKey,
  toggleBusLine,
}: any) {
  return (
    <div className="mt-10">
      <h2 className="text-xl font-semibold text-gray-700 mb-4">SL Bus Lines Overview</h2>

      {busLinesError && <p className="text-red-600 mb-2">{busLinesError}</p>}

      {busLines.length > 0 ? (
        <div className="overflow-x-auto bg-white shadow rounded-lg border border-gray-200">
          <table className="min-w-full text-sm">
            <thead className="bg-gray-100">
              <tr>
                <th className="px-4 py-2 text-left font-medium text-gray-700">Line</th>
                <th className="px-4 py-2 text-left font-medium text-gray-700">Headsign</th>
                <th className="px-4 py-2 text-left font-medium text-gray-700">Route</th>
                <th className="px-4 py-2 text-left font-medium text-gray-700">Hist. Avg Delay</th>
              </tr>
            </thead>
            <tbody>
              {busLines.map((line: BusLine) => {
                const key = `${line.lineName}-${line.directionId}`;
                const isExpanded = expandedLineKey === key;

                let histLabel = "n/a";
                if (line.histAvgDelaySeconds != null) {
                  const abs = Math.abs(line.histAvgDelaySeconds);
                  if (abs <= 5) {
                    histLabel = "on time";
                  } else {
                    histLabel =
                      line.histAvgDelaySeconds > 0
                        ? `${formatSeconds(abs)} late`
                        : `${formatSeconds(abs)} early`;
                  }
                }

                const headsignText =
                  (line.headsign && line.headsign.trim().length > 0
                    ? line.headsign
                    : line.destinationStopName) ?? "—";

                return (
                  <tr
                    key={key}
                    onClick={() => toggleBusLine(line)}
                    className={`cursor-pointer ${isExpanded ? "bg-gray-50" : ""}`}
                  >
                    <td className="px-4 py-2">{line.lineName}</td>
                    <td className="px-4 py-2">{headsignText}</td>

                    <td className="px-4 py-2">
                      {line.originStopName} → {line.destinationStopName}
                      <span className="ml-1 text-gray-500">
                        · {line.numStops} stops
                      </span>

                      {isExpanded && line.stops.length > 0 && (
                        <div className="mt-2 max-h-48 overflow-y-auto border-t border-gray-200 pt-2">
                          <strong>Stops:</strong>
                          <ol className="text-sm pl-4 space-y-1">
                            {line.stops.map((s) => (
                              <li key={`${s.stopId}-${s.stopSequence}`}>
                                {s.stopName}
                              </li>
                            ))}
                          </ol>
                        </div>
                      )}
                    </td>

                    <td className="px-4 py-2">{histLabel}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ) : (
        !busLinesError && <p className="text-gray-600">Loading bus lines…</p>
      )}
    </div>
  );
}
