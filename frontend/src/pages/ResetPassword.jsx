import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { motion } from "framer-motion";
import { KeyRound, AlertTriangle } from "lucide-react";
import client from "../api/client";
import PasswordField from "../components/PasswordField";

export default function ResetPassword() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") || "";
  const navigate = useNavigate();

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (password !== confirmPassword) {
      setError("Passwords don't match.");
      return;
    }

    setLoading(true);
    try {
      await client.post("/auth/reset-password", { token, password });
      navigate("/login", { state: { resetSuccess: true } });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (!token) {
    return (
      <div className="container" style={{ maxWidth: 420, paddingTop: 80 }}>
        <div className="card" style={{ textAlign: "center" }}>
          <AlertTriangle size={24} color="var(--red)" style={{ marginBottom: 10 }} />
          <p style={{ marginBottom: 16 }}>This reset link is missing its token. Request a new one.</p>
          <Link to="/forgot-password" className="btn btn-primary">
            Request new link
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="container" style={{ maxWidth: 420, paddingTop: 80 }}>
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
        <h1 style={{ fontSize: 28, marginBottom: 6 }}>Set a new password</h1>
        <p style={{ marginBottom: 28 }}>Make it at least 8 characters.</p>

        <form onSubmit={handleSubmit} className="card">
          {error && (
            <div className="banner-error" style={{ marginBottom: 16 }} role="alert">
              {error}
            </div>
          )}

          <div style={{ marginBottom: 16 }}>
            <label className="label" htmlFor="password">
              New password
            </label>
            <PasswordField
              id="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="new-password"
              minLength={8}
            />
          </div>

          <div style={{ marginBottom: 22 }}>
            <label className="label" htmlFor="confirm-password">
              Confirm new password
            </label>
            <PasswordField
              id="confirm-password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
              autoComplete="new-password"
              minLength={8}
            />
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
                <KeyRound size={16} /> Update password
              </>
            )}
          </motion.button>
        </form>
      </motion.div>
    </div>
  );
}
