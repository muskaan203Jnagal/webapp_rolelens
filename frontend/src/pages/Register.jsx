import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { UserPlus, Mail, User } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import PasswordField from "../components/PasswordField";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register(name, email, password);
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ maxWidth: 420, paddingTop: 80 }}>
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
        <h1 style={{ fontSize: 28, marginBottom: 6 }}>Create your account</h1>
        <p style={{ marginBottom: 28 }}>Takes less than a minute.</p>

        <form onSubmit={handleSubmit} className="card">
          {error && (
            <div className="banner-error" style={{ marginBottom: 16 }} role="alert">
              {error}
            </div>
          )}

          <div style={{ marginBottom: 16 }}>
            <label className="label" htmlFor="name">
              Name
            </label>
            <div style={{ position: "relative" }}>
              <User
                size={16}
                color="var(--text-faint)"
                style={{ position: "absolute", left: 14, top: "50%", transform: "translateY(-50%)" }}
              />
              <input
                id="name"
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
                autoComplete="name"
                style={{ paddingLeft: 38 }}
              />
            </div>
          </div>

          <div style={{ marginBottom: 16 }}>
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

          <div style={{ marginBottom: 8 }}>
            <label className="label" htmlFor="password">
              Password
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
          <p style={{ fontSize: 12, marginBottom: 22 }}>At least 8 characters.</p>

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
                <UserPlus size={17} /> Create account
              </>
            )}
          </motion.button>
        </form>

        <p style={{ marginTop: 18, textAlign: "center", fontSize: 14 }}>
          Already have an account?{" "}
          <Link to="/login" style={{ color: "var(--accent-2)" }}>
            Log in
          </Link>
        </p>
      </motion.div>
    </div>
  );
}
