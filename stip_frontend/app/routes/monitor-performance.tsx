import { useEffect, useState } from "react";
import type { Route } from "../../.react-router/types/app/+types/root";
import { Button, Card } from "~/components/ui";
import { FiActivity, FiTrendingUp } from "react-icons/fi";
import { Link } from "react-router-dom";
import MetricsListView from "~/components/MetricsListView";
import { ML_API_URL } from "~/config/api";
import { PageHeader } from "~/components/common/PageHeader";
import { BackLink } from "~/components/common/BackLink";
import { LoadingSpinner } from "~/components/common/LoadingSpinner";
import { ErrorAlert } from "~/components/common/ErrorAlert";
import { EmptyState } from "~/components/common/EmptyState";

export function meta({ }: Route.MetaArgs) {
    return [
        { title: "STIP - Monitor Model Performance" },
        { name: "description", content: "Monitor model performance metrics" },
    ];
}

type Model = {
    id: number;
    name: string;
    current_version: {
        version: string;
        created_at: string;
        metrics?: {
            regression?: { tolerance_accuracy: number; mae?: number; rmse?: number };
            classification?: { accuracy: number; precision?: number; recall?: number };
        };
    };
};

export default function MonitorPerformancePage() {
    const [modelStats, setModelStats] = useState<Model[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const ML_URL = `${ML_API_URL}/models/`
    async function fetchModels() {
        setLoading(true);
        setError("");

        try {
            // Send an asynchronous request to the backend
            const res = await fetch(ML_URL);
            // Store the JSON response within a const
            const data = await res.json();
            setModelStats(data);
        } catch (err: any) {
            setError("Failed to fetch models");
        } finally {
            // Set the loading statement to false since the requested data has arrived
            setLoading(false);
        }
    }

    useEffect(() => {
        fetchModels();
    }, []);

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-slate-50 to-blue-100 py-8">
            <div className="max-w-5xl mx-auto px-4 sm:px-6">
                <BackLink to="/admin" />

                <PageHeader
                    title="Monitor Performance"
                    description="View accuracy and metrics for each model"
                    icon={<FiActivity />}
                />

                <ErrorAlert message={error} onRetry={fetchModels} />

                {loading ? (
                    <LoadingSpinner />
                ) : modelStats.length === 0 ? (
                    <EmptyState message="No model metrics found" />
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        {modelStats.map((model) => {
                            const regAcc = model.current_version?.metrics?.regression?.tolerance_accuracy;
                            const classAcc = model.current_version?.metrics?.classification?.accuracy;

                            return (
                                <Card key={model.id} padding="lg">
                                    <div className="flex items-start gap-4 mb-6">
                                        <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                                            <FiTrendingUp className="w-5 h-5 text-blue-500" />
                                        </div>
                                        <div>
                                            <h4 className="font-semibold text-blue-600">{model.name}</h4>
                                            <p className="text-sm text-gray-500">
                                                Version {model.current_version?.version || "1.0"}
                                            </p>
                                        </div>
                                    </div>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="bg-gray-50 rounded-xl p-4">
                                            <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">
                                                Regression Accuracy
                                            </p>
                                            <p className="text-2xl font-bold text-blue-600">
                                                {regAcc ? `${(regAcc * 100).toFixed(1)}%` : "N/A"}
                                            </p>
                                        </div>
                                        <div className="bg-gray-50 rounded-xl p-4">
                                            <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">
                                                Classification Accuracy
                                            </p>
                                            <p className="text-2xl font-bold text-green-600">
                                                {classAcc ? `${(classAcc * 100).toFixed(1)}%` : "N/A"}
                                            </p>
                                        </div>
                                    </div>

                                    <div className="mt-4 pt-4 border-t border-gray-100">
                                        <p className="text-xs text-gray-400">
                                            Last updated:{" "}
                                            {model.current_version?.created_at
                                                ? new Date(model.current_version.created_at).toLocaleString()
                                                : "Unknown"}
                                        </p>
                                    </div>
                                </Card>
                            );
                        })}
                    </div>
                )}
            </div>
        </div>
    );
}