import { Card } from "~/components/ui";

interface EmptyStateProps {
    message?: string;
}

export function EmptyState({ message = "No data found" }: EmptyStateProps) {
    return (
        <Card padding="lg" className="text-center">
            <p className="text-gray-500">{message}</p>
        </Card>
    );
}
