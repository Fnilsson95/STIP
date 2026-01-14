import { FaGitlab } from "react-icons/fa";

export function Footer() {
  return (
    <footer className="bg-white border-t border-gray-100 py-6">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-gray-500 text-center sm:text-left">
            © {new Date().getFullYear()} STIP - Stockholm Transit Intelligence Platform | All rights reserved
          </p>
          <a
            href="https://git.chalmers.se/courses/dit826/2025/team8"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-2 text-gray-500 hover:text-blue-600 transition-colors"
          >
            <FaGitlab className="w-5 h-5" />
            <span className="text-sm">GitLab</span>
          </a>
        </div>
      </div>
    </footer>
  );
}
