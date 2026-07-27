import { useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Mail, Send, ArrowLeft } from "lucide-react";
import client from "../api/client";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [devLink, setDevLink] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    setDevLink("");
    setLoading(true);
    try {
      const res = await client.post("/auth/forgot-password", { email });
      setMessage(res.data.message);
      if (res.data.dev_reset_link) setDevLink(res.data.dev_reset_link);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ maxWidth: 420, paddingTop: 80 }}>
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
        <h1 style={{ fontSize: 28, marginBottom: 6 }}>Reset your password</h1>
        <p style={{ marginBottom: 28 }}>Enter your email and we'll send you a reset link.</p>

        <form onSubmit={handleSubmit} className="card">
          {error && (
            <div className="banner-error" style={{ marginBottom: 16 }} role="alert">
              {error}
            </div>
          )}

          {message && (
            <div
              style={{
                background: "var(--green-soft)",
                border: "1px solid rgba(85,185,138,0.35)",
                color: "var(--green)",
                padding: "13px 16px",
                borderRadius: "var(--radius-sm)",
                fontSize: 14,
                marginBottom: 16,
              }}
              role="status"
            >
              {message}
            </div>
          )}

          {devLink && (
            <div
              style={{
                background: "var(--surface-2)",
                border: "1px dashed var(--border)",
                borderRadius: "var(--radius-sm)",
                padding: "12px 14px",
                marginBottom: 16,
                fontSize: 13,
              }}
            >
              <p style={{ marginBottom: 6, color: "var(--text-faint)" }}>
                No email server configured — here's your link for local testing:
              </p>
              <Link to={devLink.replace(window.location.origin, "")} style={{ color: "var(--accent-2)", wordBreak: "break-all" }}>
                {devLink}
              </Link>
            </div>
          )}

          <div style={{ marginBottom: 22 }}>
            <label className="label" htmlFor="email">
              Email
            </label>
            <div style={{ position: "relative" }}>
              <Mail
                size={16}
                color="var(--text-faint)"
                style={{ position: "absolute", left: 14, top: "50%", transform: "translateY(-50%)" }}
              />
              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="email"
                style={{ paddingLeft: 38 }}
              />
            </div>
          </div>

          <motion.button
            type="submit"
            className="btn btn-primary btn-block"
            disabled={loading}
            whileTap={{ scale: 0.98 }}
          >
            {loading ? (
              <span className="spinner" />
            ) : (
              <>
                <Send size={16} /> Send reset link
              </>
            )}
          </motion.button>
        </form>

        <p style={{ marginTop: 18, textAlign: "center", fontSize: 14 }}>
          <Link to="/login" style={{ color: "var(--accent-2)", display: "inline-flex", alignItems: "center", gap: 6 }}>
            <ArrowLeft size={14} /> Back to login
          </Link>
        </p>
      </motion.div>
    </div>
  );
}
