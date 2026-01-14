import type { ReactNode } from "react";
import { FiCheck, FiAlertTriangle } from "react-icons/fi";
import { Card } from "~/components/ui";

type StatusType = "loading" | "success" | "error";

interface StatusMessageProps {
    type: StatusType;
    title: string;
    children?: ReactNode;
    className?: string;
}

export function StatusMessage({ type, title, children, className = "" }: StatusMessageProps) {
    const styles = {
        loading: {
            card: "border-blue-200 !bg-blue-50",
            iconBg: "bg-blue-100",
            iconColor: "text-blue-600",
            titleColor: "text-blue-800",
            textColor: "text-blue-700",
            icon: (
                <div className="animate-spin w-5 h-5 border-2 border-blue-600 border-t-transparent rounded-full" />
            ),
        },
        success: {
            card: "border-green-200 !bg-green-50",
            iconBg: "bg-green-100",
            iconColor: "text-green-600",
            titleColor: "text-green-800",
            textColor: "text-green-700",
            icon: <FiCheck className="w-5 h-5 text-green-600" />,
        },
        error: {
            card: "border-red-200 !bg-red-50",
            iconBg: "bg-red-100",
            iconColor: "text-red-600",
            titleColor: "text-red-800",
            textColor: "text-red-700",
            icon: <FiAlertTriangle className="w-5 h-5 text-red-600" />,
        },
    };

    const style = styles[type];

    return (
        <Card padding="lg" className={`mb-6 ${style.card} ${className}`}>
            <div className="flex items-start gap-4">
                <div className={`w-10 h-10 ${style.iconBg} rounded-full flex items-center justify-center`}>
                    {style.icon}
                </div>
                <div>
                    <h3 className={`font-semibold ${style.titleColor}`}>{title}</h3>
                    {children && <div className={`text-sm ${style.textColor} mt-1`}>{children}</div>}
                </div>
            </div>
        </Card>
    );
}
