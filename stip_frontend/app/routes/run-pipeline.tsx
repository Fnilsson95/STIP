import { useState } from "react";
import type { Route } from "../../.react-router/types/app/+types/root";
import { Button, Card, Input } from "~/components/ui";
import { FiDatabase } from "react-icons/fi";
import { Link } from "react-router-dom";
import { ML_API_URL } from "../config/api";
import { PageHeader } from "~/components/common/PageHeader";
import { BackLink } from "~/components/common/BackLink";
import { ErrorAlert } from "~/components/common/ErrorAlert";
import { StatusMessage } from "~/components/common/StatusMessage";

export function meta({ }: Route.MetaArgs) {
    return [
        { title: "STIP - Run Data Pipeline" },
        { name: "description", content: "Run the data pipeline with date range" },
    ];
}

export default function DataPipelinePage() {
    const [startDate, setStartDate] = useState("");
    const [endDate, setEndDate] = useState("");
    const [interval, setInterval] = useState("1");

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [response, setResponse] = useState<any>(null);

    async function handleRunPipeline() {
        setLoading(true);
        setError("");
        setResponse(null);

        if (!startDate || !endDate || !interval) {
            setError("Please fill in all fields to continue.");
            setLoading(false);
            return;
        }

        try {
            if (!startDate || !endDate || !interval) {
                setError("Please fill in all fields");
                setLoading(false);
                return;
            }

            const url = `${ML_API_URL}/data-pipeline?start=${startDate}&end=${endDate}&interval=${interval}`;
            const res = await fetch(url, { method: "GET" });

            if (!res.ok) {
                throw new Error("Pipeline failed to start. Please check your connection and try again.");
            }

            const data = await res.json();
            setResponse(data);
        } catch (err: any) {
            setError(err.message || "Failed to run pipeline. Please try again.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-slate-50 to-blue-100 py-8">
            <div className="max-w-2xl mx-auto px-4 sm:px-6">
                <BackLink to="/admin" />

                <PageHeader
                    title="Run Data Pipeline"
                    description="Process and update transit data"
                    icon={<FiDatabase />}
                />

                {/* Form Card */}
                <Card padding="lg">
                    {response && (
                        <StatusMessage type="success" title="Pipeline started successfully!" className="mb-6">
                            <p className="mt-1">
                                Processing data from {startDate} to {endDate}
                            </p>
                        </StatusMessage>
                    )}

                    <ErrorAlert message={error} className="mb-6" />

                    <div className="space-y-6">
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                                    Start Date
                                </label>
                                <input
                                    type="date"
                                    value={startDate}
                                    onChange={(e) => setStartDate(e.target.value)}
                                    className="w-full bg-gray-100 border border-gray-200 rounded-lg px-4 py-3 text-gray-900 
                    focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                                    End Date
                                </label>
                                <input
                                    type="date"
                                    value={endDate}
                                    onChange={(e) => setEndDate(e.target.value)}
                                    className="w-full bg-gray-100 border border-gray-200 rounded-lg px-4 py-3 text-gray-900 
                    focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1.5">
                                Week Interval
                            </label>
                            <input
                                type="number"
                                min="1"
                                value={interval}
                                onChange={(e) => setInterval(e.target.value)}
                                placeholder="1"
                                className="w-full bg-gray-100 border border-gray-200 rounded-lg px-4 py-3 text-gray-900 
                  focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                            />
                            <p className="text-xs text-gray-500 mt-1">
                                Number of weeks between data fetches
                            </p>
                        </div>

                        <Button
                            fullWidth
                            size="lg"
                            loading={loading}
                            onClick={handleRunPipeline}
                            leftIcon={<FiDatabase className="w-4 h-4" />}
                        >
                            {loading ? "Running Pipeline..." : "Run Pipeline"}
                        </Button>
                    </div>
                </Card>
            </div>
        </div>
    );
}