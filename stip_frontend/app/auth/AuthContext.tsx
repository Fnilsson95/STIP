import { createContext, useContext, useEffect, useState } from "react";

interface AuthContextType {
  token: string | null;
  isAdmin: boolean;
  isHydrated: boolean;
  isClient: boolean;
  isLoggedIn: boolean;
  login: (token: string, isAdmin: boolean) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

function sanitizeToken(raw: string | null): string | null {
  if (!raw) return null;
  const t = raw.trim();
  if (!t || t === "null" || t === "undefined") return null;
  return t;
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setToken] = useState<string | null>(null);
  const [isAdmin, setIsAdmin] = useState(false);
  const [isHydrated, setIsHydrated] = useState(false);
  const [isClient, setIsClient] = useState(false);

  // ✅ Client-only hydration (SSR safe)
  useEffect(() => {
    setIsClient(true);

    const storedToken = sanitizeToken(localStorage.getItem("token"));
    const storedAdmin = localStorage.getItem("isAdmin") === "true";

    if (storedToken) {
      setToken(storedToken);
      setIsAdmin(storedAdmin);
    } else {
      localStorage.removeItem("token");
      localStorage.removeItem("isAdmin");
      setToken(null);
      setIsAdmin(false);
    }

    setIsHydrated(true);
  }, []);

  function login(jwt: string, admin: boolean) {
    const clean = sanitizeToken(jwt);
    if (!clean) return;

    localStorage.setItem("token", clean);
    localStorage.setItem("isAdmin", String(admin));
    setToken(clean);
    setIsAdmin(admin);
  }

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("isAdmin");
    setToken(null);
    setIsAdmin(false);
  }

  return (
    <AuthContext.Provider
      value={{
        token,
        isAdmin,
        isHydrated,
        isClient,
        isLoggedIn: !!token,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextType {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within <AuthProvider>");
  }
  return ctx;
}
