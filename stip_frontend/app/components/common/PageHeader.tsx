import type { ReactNode } from "react";

interface PageHeaderProps {
    title: string;
    description: string;
    icon?: ReactNode;
}

export function PageHeader({ title, description, icon }: PageHeaderProps) {
    return (
        <div className="flex items-center gap-4 mb-8">
            {icon && (
                <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center">
                    <div className="text-blue-600 [&>svg]:w-6 [&>svg]:h-6">
                        {icon}
                    </div>
                </div>
            )}
            <div>
                <h1 className="text-2xl font-bold text-blue-600">{title}</h1>
                <p className="text-gray-500">{description}</p>
            </div>
        </div>
    );
}
