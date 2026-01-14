// app/routes/user/components/TripSearchForm.tsx
import DatePicker from "react-datepicker";
import type { ReactDatePickerProps } from "react-datepicker";
import "react-datepicker/dist/react-datepicker.css";

type Props = {
  origin: string;
  destination: string;
  setOrigin: (v: string) => void;
  setDestination: (v: string) => void;

  time: Date;
  setTime: (d: Date) => void;

  loading: boolean;
  error: string | null;
  onSubmit: (e: React.FormEvent<HTMLFormElement>) => void;
};

export function TripSearchForm({
  origin,
  destination,
  setOrigin,
  setDestination,
  time,
  setTime,
  loading,
  error,
  onSubmit,
}: Props) {
  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-5 mb-6">
      <form onSubmit={onSubmit} className="space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <input
            className="w-full rounded-xl border border-gray-200 bg-gray-50 px-4 py-3 text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-200"
            placeholder="Origin stop"
            value={origin}
            onChange={(e) => setOrigin(e.target.value)}
            disabled={loading}
          />
          <input
            className="w-full rounded-xl border border-gray-200 bg-gray-50 px-4 py-3 text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-200"
            placeholder="Destination stop"
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            disabled={loading}
          />
        </div>

        {/* Date/time picker (kept styled and cohesive) */}
        <div className="flex flex-col sm:flex-row sm:items-center gap-2">
          <span className="text-sm font-semibold text-gray-700">
            Departure date & time
          </span>

          <div className="w-full sm:w-auto">
            <DatePicker
              showTimeSelect
              timeIntervals={15}
              selected={time}
              onChange={(d: Date | null) => d && setTime(d)}
              timeFormat="HH:mm"
              dateFormat="yyyy-MM-dd HH:mm"
              className="w-full sm:w-[240px] rounded-xl border border-gray-200 bg-gray-50 px-4 py-3 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-200"
            />
          </div>
        </div>

        {error && <p className="text-red-600 text-sm">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 transition disabled:opacity-60"
        >
          {loading ? "Searching…" : "Search Trips"}
        </button>
      </form>
    </div>
  );
}
