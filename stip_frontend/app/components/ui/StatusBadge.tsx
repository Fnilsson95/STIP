import React from "react";
import { FiCheck, FiX } from "react-icons/fi";

export interface StatusBadgeProps {
    status: "active" | "inactive";
    showIcon?: boolean;
    className?: string;
}

export function StatusBadge({
    status,
    showIcon = true,
    className = "",
}: StatusBadgeProps) {
    const isActive = status === "active";

    return (
        <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium
        ${isActive
                    ? "bg-green-100 text-green-700"
                    : "bg-gray-100 text-gray-600"
                } ${className}`}
        >
            {showIcon && (
                isActive ? (
                    <FiCheck className="w-3.5 h-3.5" />
                ) : (
                    <FiX className="w-3.5 h-3.5" />
                )
            )}
            {isActive ? "Active" : "Inactive"}
        </span>
    );
}
