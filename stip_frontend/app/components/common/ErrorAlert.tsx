import { Button } from "~/components/ui";

interface ErrorAlertProps {
    message: string;
    onRetry?: () => void;
    className?: string;
}

export function ErrorAlert({ message, onRetry, className = "" }: ErrorAlertProps) {
    if (!message) return null;

    return (
        <div className={`p-4 bg-red-50 border border-red-200 rounded-xl mb-6 ${className}`}>
            <p className="text-red-600">{message}</p>
            {onRetry && (
                <Button
                    variant="outline"
                    size="sm"
                    className="mt-2"
                    onClick={onRetry}
                >
                    Retry
                </Button>
            )}
        </div>
    );
}
