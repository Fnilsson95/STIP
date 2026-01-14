export function MatchedStops({ origin, destination, matchedOrigin, matchedDestination }: any) {
    if (!matchedOrigin && !matchedDestination) return null;
  
    return (
      <div className="mb-6 p-4 bg-blue-50 border border-blue-100 rounded-xl">
        <p className="text-sm text-blue-700">
          <span className="font-medium">Route:</span>{" "}
          {matchedOrigin?.name || origin} → {matchedDestination?.name || destination}
        </p>
      </div>
    );
  }
  