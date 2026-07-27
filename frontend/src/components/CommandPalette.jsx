import { useState, useEffect, useMemo } from "react";
import { useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { LayoutDashboard, History, LogOut, Sun, Moon, Search } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

export default function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [activeIndex, setActiveIndex] = useState(0);
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const actions = useMemo(() => {
    if (!user) return [];
    return [
      { id: "dashboard", label: "Go to Dashboard", icon: LayoutDashboard, run: () => navigate("/") },
      { id: "history", label: "Go to History", icon: History, run: () => navigate("/history") },
      {
        id: "theme",
        label: theme === "dark" ? "Switch to light theme" : "Switch to dark theme",
        icon: theme === "dark" ? Sun : Moon,
        run: toggleTheme,
      },
      {
        id: "logout",
        label: "Log out",
        icon: LogOut,
        run: async () => {
          await logout();
          navigate("/login");
        },
      },
    ];
  }, [user, theme, toggleTheme, logout, navigate]);

  const filtered = query.trim()
    ? actions.filter((a) => a.label.toLowerCase().includes(query.trim().toLowerCase()))
    : actions;

  useEffect(() => {
    function handleKeyDown(e) {
      const isModifierK = (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k";
      if (isModifierK && user) {
        e.preventDefault();
        setOpen((v) => !v);
      } else if (e.key === "Escape" && open) {
        setOpen(false);
      }
    }
    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, [open, user]);

  useEffect(() => {
    if (open) {
      setQuery("");
      setActiveIndex(0);
    }
  }, [open]);

  useEffect(() => {
    setActiveIndex(0);
  }, [query]);

  const runAction = (action) => {
    setOpen(false);
    action.run();
  };

  const handleInputKeyDown = (e) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActiveIndex((i) => Math.min(i + 1, filtered.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActiveIndex((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter" && filtered[activeIndex]) {
      runAction(filtered[activeIndex]);
    }
  };

  if (!user) return null;

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          style={{
            position: "fixed",
            inset: 0,
            background: "rgba(10,11,14,0.55)",
            backdropFilter: "blur(3px)",
            display: "flex",
            alignItems: "flex-start",
            justifyContent: "center",
            paddingTop: "12vh",
            zIndex: 200,
          }}
          onClick={() => setOpen(false)}
        >
          <motion.div
            initial={{ opacity: 0, y: -10, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -6, scale: 0.98 }}
            transition={{ duration: 0.15 }}
            onClick={(e) => e.stopPropagation()}
            role="dialog"
            aria-label="Command palette"
            style={{
              width: "100%",
              maxWidth: 480,
              margin: "0 20px",
              background: "var(--surface-raised)",
              border: "1px solid var(--border)",
              borderRadius: "var(--radius)",
              boxShadow: "var(--shadow)",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 10,
                padding: "14px 16px",
                borderBottom: "1px solid var(--border)",
              }}
            >
              <Search size={16} color="var(--text-faint)" />
              <input
                autoFocus
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={handleInputKeyDown}
                placeholder="Type a command…"
                aria-label="Search commands"
                style={{
                  border: "none",
                  background: "none",
                  padding: 0,
                  fontSize: 15,
                  flex: 1,
                }}
              />
              <kbd
                style={{
                  fontFamily: "var(--font-mono)",
                  fontSize: 11,
                  color: "var(--text-faint)",
                  border: "1px solid var(--border)",
                  borderRadius: 4,
                  padding: "2px 6px",
                }}
              >
                Esc
              </kbd>
            </div>

            <div style={{ maxHeight: 280, overflowY: "auto", padding: 6 }}>
              {filtered.length === 0 && (
                <p style={{ padding: "16px 12px", fontSize: 14, color: "var(--text-faint)" }}>No matching commands.</p>
              )}
              {filtered.map((action, i) => {
                const Icon = action.icon;
                return (
                  <button
                    key={action.id}
                    type="button"
                    onClick={() => runAction(action)}
                    onMouseEnter={() => setActiveIndex(i)}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 10,
                      width: "100%",
                      textAlign: "left",
                      background: i === activeIndex ? "var(--surface-2)" : "transparent",
                      border: "none",
                      borderRadius: "var(--radius-sm)",
                      padding: "10px 12px",
                      fontSize: 14,
                      color: "var(--text)",
                      cursor: "pointer",
                    }}
                  >
                    <Icon size={16} color="var(--text-dim)" />
                    {action.label}
                  </button>
                );
              })}
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
