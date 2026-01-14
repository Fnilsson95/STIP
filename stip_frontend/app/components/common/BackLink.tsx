import { Link } from "react-router-dom";
import { FiArrowLeft } from "react-icons/fi";

interface BackLinkProps {
    to: string;
    label?: string;
    className?: string;
}

export function BackLink({ to, label = "Back to Dashboard", className = "" }: BackLinkProps) {
    return (
        <Link
            to={to}
            className={`inline-flex items-center gap-2 text-gray-600 hover:text-blue-600 mb-6 transition-colors ${className}`}
        >
            <FiArrowLeft className="w-4 h-4" />
            {label}
        </Link>
    );
}
