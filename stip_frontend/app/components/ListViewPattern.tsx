import React from "react";
import { Card, StatusBadge } from "~/components/ui";
import { FiRefreshCw } from "react-icons/fi";

type Model = {
    id: number;
    name: string;
    current_version: {
        version: string;
        created_at: string;
    };
};

type ListViewPatternProps = {
    models: Model[];
};

export default function ListViewPattern({ models }: ListViewPatternProps) {
    if (models.length === 0) {
        return (
            <Card padding="lg" className="text-center">
                <p className="text-gray-500">No models found</p>
            </Card>
        );
    }

    return (
        <div className="space-y-4">
            <h2 className="text-lg font-semibold text-gray-700 text-left">
                All Models ({models.length})
            </h2>
            {models.map((model, index) => (
                <Card key={model.id} padding="lg">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-4">
                            <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                                <FiRefreshCw className="w-5 h-5 text-blue-500" />
                            </div>
                            <div className="text-left">
                                <h4 className="font-semibold text-blue-600">{model.name}</h4>
                                <p className="text-sm text-gray-500">
                                    Version: {model.current_version?.version || "1.0"}
                                </p>
                                <p className="text-xs text-gray-400 mt-0.5">
                                    Created:{" "}
                                    {model.current_version?.created_at
                                        ? new Date(model.current_version.created_at).toLocaleDateString()
                                        : "Unknown"}
                                </p>
                            </div>
                        </div>
                        <StatusBadge status={index < 2 ? "active" : "inactive"} />
                    </div>
                </Card>
            ))}
        </div>
    );
}