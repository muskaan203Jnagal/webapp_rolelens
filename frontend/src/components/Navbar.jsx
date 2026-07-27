import { useState, useRef, useEffect } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { LogOut, ChevronDown, User, History as HistoryIcon, LayoutDashboard, Sun, Moon } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    function handleClickOutside(e) {
      if (menuRef.current && !menuRef.current.contains(e.target)) {
        setMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleLogout = async () => {
    setMenuOpen(false);
    try {
      await logout();
      navigate("/login");
    } catch {
      // logout is best-effort on the client; session cookie is cleared server-side regardless
    }
  };

  return (
    <header
      style={{
        borderBottom: "1px solid var(--border)",
        position: "sticky",
        top: 0,
        background: "var(--header-bg)",
        backdropFilter: "blur(10px)",
        zIndex: 20,
      }}
    >
      <div
        className="container"
        style={{ display: "flex", alignItems: "center", justifyContent: "space-between", height: 68 }}
      >
        <Link to="/" style={{ display: "flex", alignItems: "center", gap: 10, textDecoration: "none" }}>
          <ApertureMark />
          <span style={{ fontFamily: "var(--font-display)", fontWeight: 700, fontSize: 19, color: "var(--text)" }}>
            RoleLens
          </span>
        </Link>

        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              width: 36,
              height: 36,
              borderRadius: "50%",
              background: "var(--surface-2)",
              border: "1px solid var(--border)",
              color: "var(--text-dim)",
              cursor: "pointer",
              flexShrink: 0,
            }}
          >
            {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
          </button>

          {user && (
          <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <NavLink
              to="/"
              end
              style={({ isActive }) => ({
                display: "flex",
                alignItems: "center",
                gap: 7,
                fontSize: 14,
                fontWeight: 500,
                color: isActive ? "var(--accent-2)" : "var(--text-dim)",
                textDecoration: "none",
              })}
            >
              <LayoutDashboard size={16} />
              <span className="hide-mobile">Dashboard</span>
            </NavLink>

            <NavLink
              to="/history"
              style={({ isActive }) => ({
                display: "flex",
                alignItems: "center",
                gap: 7,
                fontSize: 14,
                fontWeight: 500,
                color: isActive ? "var(--accent-2)" : "var(--text-dim)",
                textDecoration: "none",
              })}
            >
              <HistoryIcon size={16} />
              <span className="hide-mobile">History</span>
            </NavLink>

            <span
              className="hide-mobile"
              style={{
                display: "flex",
                alignItems: "center",
                gap: 4,
                fontSize: 11,
                color: "var(--text-faint)",
                fontFamily: "var(--font-mono)",
                border: "1px solid var(--border)",
                borderRadius: 5,
                padding: "3px 7px",
              }}
              title="Open command palette"
            >
              {navigator.platform?.toUpperCase().includes("MAC") ? "⌘" : "Ctrl"}+K
            </span>

            <div ref={menuRef} style={{ position: "relative" }}>
            <button
              type="button"
              onClick={() => setMenuOpen((v) => !v)}
              aria-haspopup="true"
              aria-expanded={menuOpen}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 10,
                background: "var(--surface-2)",
                border: "1px solid var(--border)",
                borderRadius: 999,
                padding: "6px 14px 6px 6px",
                cursor: "pointer",
                color: "var(--text)",
                transition: "border-color 0.15s ease",
              }}
              onMouseEnter={(e) => (e.currentTarget.style.borderColor = "var(--accent)")}
              onMouseLeave={(e) => (e.currentTarget.style.borderColor = "var(--border)")}
            >
              <span
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: "50%",
                  background: "linear-gradient(180deg, var(--accent-2), var(--accent))",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "#1a1406",
                  fontWeight: 700,
                  fontSize: 13,
                  fontFamily: "var(--font-display)",
                  flexShrink: 0,
                }}
              >
                {user.name?.[0]?.toUpperCase() || <User size={14} />}
              </span>
              <span className="hide-mobile label" style={{ margin: 0, color: "var(--text)" }}>
                {user.name}
              </span>
              <ChevronDown
                size={16}
                color="var(--text-faint)"
                style={{ transition: "transform 0.15s ease", transform: menuOpen ? "rotate(180deg)" : "none" }}
              />
            </button>

            <AnimatePresence>
              {menuOpen && (
                <motion.div
                  role="menu"
                  initial={{ opacity: 0, y: -6, scale: 0.97 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: -6, scale: 0.97 }}
                  transition={{ duration: 0.15, ease: "easeOut" }}
                  style={{
                    position: "absolute",
                    right: 0,
                    top: "calc(100% + 8px)",
                    minWidth: 190,
                    background: "var(--surface-raised)",
                    border: "1px solid var(--border)",
                    borderRadius: "var(--radius-sm)",
                    boxShadow: "var(--shadow)",
                    overflow: "hidden",
                  }}
                >
                  <div style={{ padding: "12px 14px", borderBottom: "1px solid var(--border)" }}>
                    <p style={{ color: "var(--text)", fontSize: 14, fontWeight: 600 }}>{user.name}</p>
                    <p style={{ fontSize: 12, marginTop: 2 }}>{user.email}</p>
                  </div>
                  <button
                    type="button"
                    role="menuitem"
                    onClick={handleLogout}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 8,
                      width: "100%",
                      background: "none",
                      border: "none",
                      color: "var(--red)",
                      padding: "12px 14px",
                      fontSize: 14,
                      fontWeight: 500,
                      cursor: "pointer",
                      textAlign: "left",
                    }}
                  >
                    <LogOut size={16} />
                    Log out
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
            </div>
          </div>
          )}
        </div>
      </div>
    </header>
  );
}

function ApertureMark() {
  return (
    <svg width="26" height="26" viewBox="0 0 26 26" fill="none" aria-hidden="true">
      <circle cx="13" cy="13" r="12" stroke="var(--accent)" strokeWidth="1.5" />
      {[0, 60, 120, 180, 240, 300].map((deg) => (
        <line
          key={deg}
          x1="13"
          y1="13"
          x2="13"
          y2="3"
          stroke="var(--accent)"
          strokeWidth="1.5"
          transform={`rotate(${deg} 13 13)`}
          opacity="0.85"
        />
      ))}
      <circle cx="13" cy="13" r="3.5" fill="var(--accent)" />
    </svg>
  );
}
