import { Link, useLocation, useNavigate } from "react-router-dom";
import { FiMapPin, FiLogOut, FiSettings, FiMenu, FiX } from "react-icons/fi";
import { useState } from "react";
import { useAuth } from "~/auth/AuthContext";

export function Navbar() {
  const auth = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  // DO NOT render during SSR or before hydration
  if (!auth.isClient || !auth.isHydrated) {
    return null;
  }

  const isLoggedIn = auth.isLoggedIn;
  const isAdmin = auth.isAdmin;

  function handleLogout() {
    auth.logout();
    setMobileMenuOpen(false);
    navigate("/", { replace: true });
  }

  return (
    <nav className="bg-white shadow-sm border-b border-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          {/* ===== Logo ===== */}
          <Link
            to={isLoggedIn ? (isAdmin ? "/admin" : "/user") : "/"}
            onClick={() => setMobileMenuOpen(false)}
            className="flex items-center gap-3"
          >
            <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center">
              <FiMapPin className="w-5 h-5 text-white" />
            </div>

            <div>
              <span className="text-lg font-semibold text-blue-600">
                {isLoggedIn && isAdmin ? "Admin Dashboard" : "STIP"}
              </span>
              {isLoggedIn && isAdmin && (
                <span className="block text-xs text-gray-500">
                  System Management
                </span>
              )}
            </div>
          </Link>

          {/* ===== Desktop Nav ===== */}
          <div className="hidden md:flex items-center gap-2">
            {isLoggedIn ? (
              <>
                {!isAdmin && (
                  <Link
                    to="/user"
                    className={`px-4 py-2 rounded-lg text-sm font-medium ${location.pathname === "/user"
                        ? "bg-blue-50 text-blue-600"
                        : "text-gray-600 hover:bg-gray-50"
                      }`}
                  >
                    Plan Trip
                  </Link>
                )}

                {isAdmin && (
                  <Link
                    to="/admin"
                    className={`flex items-center gap-2 px-6 py-2 rounded-lg text-sm font-medium ${location.pathname.startsWith("/admin")
                        ? "bg-blue-50 text-blue-600"
                        : "text-gray-600 hover:bg-gray-50"
                      }`}
                  >
                    <FiSettings className="w-4 h-4" />
                    Admin
                  </Link>
                )}

                <button
                  onClick={handleLogout}
                  className="flex items-center gap-2 px-6 py-2 rounded-lg text-sm font-medium bg-blue-600 text-white hover:bg-blue-700"
                >
                  <FiLogOut className="w-4 h-4" />
                  Log Out
                </button>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-50"
                >
                  Sign in
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 rounded-lg text-sm font-medium bg-blue-600 text-white hover:bg-blue-700"
                >
                  Register
                </Link>
              </>
            )}
          </div>

          {/* ===== Mobile Toggle ===== */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-2 rounded-lg text-gray-600 hover:bg-gray-50"
          >
            {mobileMenuOpen ? <FiX /> : <FiMenu />}
          </button>
        </div>
      </div>

      {/* ===== Mobile Menu ===== */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-gray-100 px-4 py-3 space-y-2">
          {isLoggedIn ? (
            <>
              {!isAdmin && (
                <Link to="/user" onClick={() => setMobileMenuOpen(false)}>
                  Plan Trip
                </Link>
              )}

              {isAdmin && (
                <Link to="/admin" onClick={() => setMobileMenuOpen(false)}>
                  Admin
                </Link>
              )}

              <button
                onClick={handleLogout}
                className="w-full bg-blue-600 text-white px-4 py-2 rounded-lg"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" onClick={() => setMobileMenuOpen(false)}>
                Sign in
              </Link>
              <Link
                to="/register"
                onClick={() => setMobileMenuOpen(false)}
                className="block bg-blue-600 text-white text-center px-4 py-2 rounded-lg"
              >
                Register
              </Link>
            </>
          )}
        </div>
      )}
    </nav>
  );
}
