// Outlet: renders child routes
import { Outlet, Scripts, ScrollRestoration, Meta, Links } from "react-router";
import "./app.css";

import { Footer } from "./components/layout/Footer";
import { Navbar } from "./components/layout/Navbar";
import { AuthProvider } from "~/auth/AuthContext";

/**
 * Layout - The HTML document wrapper.
 * React Router automatically injects this at the top-level.
 */
export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <Meta />
        <Links />
      </head>
      <body>
        {children}
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}

/**
 * Root - Top-level UI for all pages (navbar, footer, etc.)
 * This is rendered *inside* <body> by Layout().
 */
export default function Root() {
  return (
    <AuthProvider>
      <div className="flex min-h-screen flex-col bg-slate-50">
        <Navbar />
        <main className="flex-1">
          <Outlet />
        </main>
        <Footer />
      </div>
    </AuthProvider>
  );
}
