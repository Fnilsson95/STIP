import { useState, useEffect } from "react";
import type { Route } from "../../.react-router/types/app/+types/root";
import { Button, Card } from "~/components/ui";
import { FiRefreshCw } from "react-icons/fi";
import { ML_API_URL } from "../config/api";
import { PageHeader } from "~/components/common/PageHeader";
import { BackLink } from "~/components/common/BackLink";
import { LoadingSpinner } from "~/components/common/LoadingSpinner";
import { ErrorAlert } from "~/components/common/ErrorAlert";
import { StatusMessage } from "~/components/common/StatusMessage";
import { EmptyState } from "~/components/common/EmptyState";

export function meta({ }: Route.MetaArgs) {
    return [
        { title: "STIP - Re-train Model" },
        { name: "description", content: "Re-train the model" },
    ];
}

type Model = {
    id: number;
    name: string;
    current_version: {
        version: string;
        created_at: string;
    };
};

export default function RetrainModelPage() {
    const [models, setModels] = useState<Model[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [retrainedModel, setRetrainedModel] = useState<any | null>(null);
    const [retrainedModelName, setRetrainedModelName] = useState<string | null>(null);
    const [retrainLoading, setRetrainLoading] = useState<number | null>(null);
    const ML_URL = `${ML_API_URL}/models/`
    async function fetchModels() {
        setLoading(true);
        setError("");

        try {
            const res = await fetch(ML_URL);
            const data = await res.json();
            setModels(data);
        } catch (err) {
            setError("Failed to load models. Please try again.");
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        fetchModels();
    }, []);

    async function handleRetrain(model: Model) {
        setRetrainLoading(model.id);
        setError("");
        setRetrainedModel(null);

        try {
            const payload = { name: model.name };
            setRetrainedModelName(model.name)
            const res = await fetch(
                `${ML_API_URL}/models/${model.id}/retrain/`,
                {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ name: model.name }),
                }
            );

            if (!res.ok) {
                throw new Error("Training failed. Please check your connection and try again.");
            }

            const data = await res.json();
            setRetrainedModel(data);
            setRetrainedModelName(model.name);

            await fetchModels();
        } catch (err: any) {
            setError(err.message || "Failed to retrain model. Please try again.");
        } finally {
            setRetrainLoading(null);
        }
    }



    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-slate-50 to-blue-100 py-8">
            <div className="max-w-4xl mx-auto px-4 sm:px-6">
                <BackLink to="/admin" />

                <PageHeader
                    title="Re-train Model"
                    description="Select a model to retrain with latest data"
                    icon={<FiRefreshCw />}
                />

                {/* Success Message */}
                {retrainedModel && (
                    <StatusMessage type="success" title="Model Successfully Re-trained">
                        <p className="mt-1">
                            <span className="font-medium">Name:</span> {retrainedModelName}
                        </p>
                        <p>
                            <span className="font-medium">New Version:</span> {retrainedModel.version}
                        </p>
                    </StatusMessage>
                )}

                <ErrorAlert message={error} onRetry={fetchModels} />

                {/* Models Grid */}
                {loading ? (
                    <LoadingSpinner />
                ) : models.length === 0 ? (
                    <EmptyState message="No models found" />
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {models.map((m) => (
                            <Card key={m.id} padding="lg">
                                <div className="flex items-start gap-4 mb-4">
                                    <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                                        <FiRefreshCw className="w-5 h-5 text-blue-500" />
                                    </div>
                                    <div className="flex-1">
                                        <h4 className="font-semibold text-blue-600">{m.name}</h4>
                                        <p className="text-sm text-gray-500">
                                            Version: {m.current_version?.version || "1.0"}
                                        </p>
                                        <p className="text-xs text-gray-400 mt-1">
                                            Last trained:{" "}
                                            {m.current_version?.created_at
                                                ? new Date(m.current_version.created_at).toLocaleDateString()
                                                : "Unknown"}
                                        </p>
                                    </div>
                                </div>
                                <Button
                                    fullWidth
                                    loading={retrainLoading === m.id}
                                    onClick={() => handleRetrain(m)}
                                    leftIcon={<FiRefreshCw className="w-4 h-4" />}
                                >
                                    {retrainLoading === m.id ? "Retraining..." : "Re-train Model"}
                                </Button>

                            </Card>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}