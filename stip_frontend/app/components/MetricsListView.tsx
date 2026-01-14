import React from "react";
import { Card } from "~/components/ui";
import { FiTrendingUp } from "react-icons/fi";

type Model = {
    id: number;
    name: string;
    current_version: {
        version: string;
        created_at: string;
        metrics?: {
            regression?: { tolerance_accuracy: number };
            classification?: { accuracy: number };
        };
    };
};

type MetricsListViewProps = {
    modelStats: Model[];
};

export default function MetricsListView({ modelStats }: MetricsListViewProps) {
    if (modelStats.length === 0) {
        return (
            <Card padding="lg" className="text-center">
                <p className="text-gray-500">No model metrics found</p>
            </Card>
        );
    }

    return (
        <div className="space-y-4">
            <h2 className="text-lg font-semibold text-gray-700 text-left">
                Model Metrics ({modelStats.length})
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {modelStats.map((model) => {
                    const regAcc = model.current_version?.metrics?.regression?.tolerance_accuracy;
                    const classAcc = model.current_version?.metrics?.classification?.accuracy;

                    return (
                        <Card key={model.id} padding="lg">
                            <div className="flex items-start gap-4 mb-4">
                                <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                                    <FiTrendingUp className="w-5 h-5 text-blue-500" />
                                </div>
                                <div className="text-left">
                                    <h4 className="font-semibold text-blue-600">{model.name}</h4>
                                    <p className="text-sm text-gray-500">
                                        Version {model.current_version?.version || "1.0"}
                                    </p>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-3">
                                <div className="bg-gray-50 rounded-lg p-3 text-left">
                                    <p className="text-xs text-gray-500 uppercase tracking-wide">Regression</p>
                                    <p className="text-xl font-bold text-blue-600">
                                        {regAcc ? `${(regAcc * 100).toFixed(1)}%` : "N/A"}
                                    </p>
                                </div>
                                <div className="bg-gray-50 rounded-lg p-3 text-left">
                                    <p className="text-xs text-gray-500 uppercase tracking-wide">Classification</p>
                                    <p className="text-xl font-bold text-green-600">
                                        {classAcc ? `${(classAcc * 100).toFixed(1)}%` : "N/A"}
                                    </p>
                                </div>
                            </div>
                        </Card>
                    );
                })}
            </div>
        </div>
    );
}