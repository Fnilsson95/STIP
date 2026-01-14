import React from "react";

export interface CardProps {
    children: React.ReactNode;
    className?: string;
    padding?: "sm" | "md" | "lg";
    header?: React.ReactNode;
    icon?: React.ReactNode;
}

export function Card({
    children,
    className = "",
    padding = "md",
    header,
    icon,
}: CardProps) {
    const paddingStyles = {
        sm: "p-4",
        md: "p-6",
        lg: "p-8",
    };

    return (
        <div
            className={`bg-white rounded-2xl shadow-sm border border-gray-100 ${paddingStyles[padding]} ${className}`}
        >
            {(header || icon) && (
                <div className="flex items-start gap-4 mb-4">
                    {icon && (
                        <div className="flex-shrink-0 w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center text-blue-600">
                            {icon}
                        </div>
                    )}
                    {header && <div className="flex-1">{header}</div>}
                </div>
            )}
            {children}
        </div>
    );
}
