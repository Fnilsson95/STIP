import type { Route } from "../+types/root";
import type { FormEvent } from "react";
import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "~/auth/AuthContext";
import { Button, Input, Card, Logo } from "~/components/ui";
import { USER_API_URL } from "~/config/api";

export function meta({ }: Route.MetaArgs) {
  return [
    { title: "STIP – Login" },
    {
      name: "description",
      content: "Log in to STIP to manage your favourite stops and delay alerts.",
    },
  ];
}

// Django endpoint
const LOGIN_URL = `${USER_API_URL}/login/`;
// const LOGIN_URL = "http://127.0.0.1:8000/api/user/login/";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();
  const auth = useAuth();

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError(null);

    if (!username || !password) {
      setError("Please enter both username and password.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(LOGIN_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });

      if (!response.ok) {
        const message =
          response.status === 401
            ? "Invalid username or password."
            : "Login failed.";
        throw new Error(message);
      }

      const data = await response.json();

      const isAdmin = Boolean(data.is_staff || data.is_superuser);

      // Store token in context + localStorage
      auth?.login(data.access, isAdmin);

      // Redirect
      if (isAdmin) {
        navigate("/admin", { replace: true });
      } else {
        navigate("/user", { replace: true });
      }

    } catch (err: any) {
      setError(err.message ?? "Login failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-4 py-12 bg-gradient-to-br from-blue-50 via-slate-50 to-blue-100">
      <div className="w-full max-w-md">

        {/* Logo */}
        <div className="mb-8">
          <Logo size="lg" subtitle="Your journey starts here" />
        </div>

        {/* Login Card */}
        <Card padding="lg" className="shadow-lg">
          <div className="mb-6">
            <h2 className="text-xl font-semibold text-blue-600">Welcome Back</h2>
            <p className="text-sm text-gray-500 mt-1">
              Sign in to plan your trips and check departures
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Username"
              type="text"
              placeholder="johndoe"
              value={username}
              autoComplete="username"
              onChange={(e) => setUsername(e.target.value)}
              disabled={loading}
            />

            <Input
              label="Password"
              type="password"
              placeholder="••••••••"
              value={password}
              autoComplete="current-password"
              onChange={(e) => setPassword(e.target.value)}
              disabled={loading}
            />

            {error && (
              <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-sm text-red-600">{error}</p>
              </div>
            )}

            <Button
              type="submit"
              loading={loading}
              fullWidth
              size="lg"
              className="mt-6"
            >
              Sign In
            </Button>
          </form>

          <div className="mt-6 text-center space-y-3">
            <p className="text-sm text-gray-600">
              Don't have an account?{" "}
              <Link
                to="/register"
                className="text-blue-600 hover:text-blue-700 font-medium"
              >
                Sign up
              </Link>
            </p>
            <p className="text-xs text-gray-400">
              Demo: Use admin@example.com for admin access
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}