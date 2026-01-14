import React from "react";
import { FaTrain } from "react-icons/fa";

export interface LogoProps {
    size?: "sm" | "md" | "lg";
    showText?: boolean;
    subtitle?: string;
}

export function Logo({ size = "md", showText = true, subtitle }: LogoProps) {
    const sizes = {
        sm: { icon: "w-8 h-8", iconInner: "w-4 h-4", text: "text-lg" },
        md: { icon: "w-12 h-12", iconInner: "w-6 h-6", text: "text-xl" },
        lg: { icon: "w-16 h-16", iconInner: "w-8 h-8", text: "text-2xl" },
    };

    return (
        <div className="flex flex-col items-center">
            <div
                className={`${sizes[size].icon} bg-blue-600 rounded-xl flex items-center justify-center`}
            >
                <FaTrain className={`${sizes[size].iconInner} text-white`} />
            </div>
            {showText && (
                <div className="mt-3 text-center">
                    <h1 className={`${sizes[size].text} font-semibold text-blue-600`}>
                        STIP
                    </h1>
                    {subtitle && (
                        <p className="text-sm text-gray-500 mt-1">{subtitle}</p>
                    )}
                </div>
            )}
        </div>
    );
}
