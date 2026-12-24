import React, { useEffect, useState } from "react";
import { api, AuthUser } from "./api/client";
import { BrandLogoMark, IconMoon, IconSun } from "./components/Icons";
import { AdminControlCenter } from "./pages/AdminControlCenter";
import { LandingPage } from "./pages/LandingPage";
import { StudentPortal } from "./pages/StudentPortal";

export function App() {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [theme, setTheme] = useState<"light" | "dark">(() => {
    try {
      return localStorage.getItem("sv_theme") === "dark" ? "dark" : "light";
    } catch {
      return "light";
    }
  });

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("sv_theme", theme);
    } catch {
      // ignore storage errors
    }
  }, [theme]);

  useEffect(() => {
    api.me()
      .then((res) => {
        if (res.success && res.data?.email) {
          setUser(res.data);
        } else {
          setUser(null);
        }
      })
      .catch(() => setUser(null))
      .finally(() => setCheckingAuth(false));
  }, []);

  const handleLogout = async () => {
    try {
      await api.logout();
    } catch {
      // ignore network error on logout
    }
    setUser(null);
  };

  const toggleTheme = () => setTheme((t) => (t === "light" ? "dark" : "light"));

  if (checkingAuth) {
    return (
      <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 14, background: "var(--sv-navy)", color: "#FFF" }}>
        <BrandLogoMark size={48} />
        <div style={{ fontFamily: "var(--sv-font-display)", fontSize: 18, fontWeight: 700 }}>Loading STUDYVERSE AI...</div>
      </div>
    );
  }

  // 1. LOGGED OUT -> ONLY Public Website (Left side of mockup)
  if (!user) {
    return <LandingPage onAuthSuccess={setUser} theme={theme} onToggleTheme={toggleTheme} />;
  }

  // 2. ADMIN LOGGED IN -> ONLY Admin Panel (Web)
  const isAdmin = Boolean(
    user.is_admin ||
      user.is_staff ||
      user.is_superuser ||
      (user.roles || []).some((r) => ["ADMIN", "SUPER_ADMIN", "SUPERADMIN", "STAFF"].includes(r.toUpperCase()))
  );

  if (isAdmin) {
    return (
      <div style={{ minHeight: "100vh", background: "var(--sv-bg)" }}>
        <header style={{ height: 64, background: "var(--sv-navy)", color: "#FFF", padding: "0 24px", display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #1E293B", position: "sticky", top: 0, zIndex: 50 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <BrandLogoMark size={30} />
            <span style={{ fontFamily: "var(--sv-font-display)", fontWeight: 800, fontSize: 16 }}>
              STUDYVERSE <span style={{ color: "#5EEAD4" }}>ADMIN</span>
            </span>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span style={{ fontSize: 13, color: "#94A3B8" }}>{user.email}</span>
            <button className="sv-btn sv-btn-sm" onClick={toggleTheme} title="Toggle Theme">
              {theme === "light" ? <IconMoon size={15} /> : <IconSun size={15} />}
            </button>
            <button className="sv-btn sv-btn-danger sv-btn-sm" onClick={handleLogout}>Logout</button>
          </div>
        </header>
        <main className="sv-container">
          <AdminControlCenter />
        </main>
      </div>
    );
  }

  // 3. STUDENT LOGGED IN -> ONLY Student App (Right side of mockup)
  return <StudentPortal user={user} onLogout={handleLogout} theme={theme} onToggleTheme={toggleTheme} />;
}

export default App;
