import { motion } from "framer-motion";
import { CheckCircle2, XCircle, TrendingUp, Gauge, Milestone, GraduationCap, ExternalLink } from "lucide-react";

const TONE = {
  green: { color: "var(--green)", badge: "badge-green" },
  amber: { color: "var(--amber)", badge: "badge-amber" },
  red: { color: "var(--red)", badge: "badge-red" },
};

function toneFor(score) {
  if (score >= 70) return TONE.green;
  if (score >= 40) return TONE.amber;
  return TONE.red;
}

export default function MatchResult({ decoded, match }) {
  const tone = toneFor(match.match_percentage);
  const circumference = 2 * Math.PI * 52;
  const offset = circumference - (match.match_percentage / 100) * circumference;

  return (
    <motion.div
      className="card"
      style={{ marginTop: 24 }}
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, ease: "easeOut" }}
    >
      <div
        style={{
          display: "flex",
          gap: 28,
          flexWrap: "wrap",
          alignItems: "center",
        }}
      >
        {/* Signature element: aperture/iris ring standing in for a camera lens opening
            to match the amount of skill overlap - ties the visualization to the
            "RoleLens" concept instead of a generic progress bar. */}
        <svg width="130" height="130" viewBox="0 0 130 130" aria-hidden="true" style={{ flexShrink: 0 }}>
          <circle cx="65" cy="65" r="52" fill="none" stroke="var(--border)" strokeWidth="10" />
          <motion.circle
            cx="65"
            cy="65"
            r="52"
            fill="none"
            stroke={tone.color}
            strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 0.8, ease: "easeOut", delay: 0.1 }}
            transform="rotate(-90 65 65)"
          />
          <text
            x="65"
            y="60"
            textAnchor="middle"
            fontFamily="Space Grotesk, sans-serif"
            fontSize="28"
            fontWeight="700"
            fill="var(--text)"
          >
            {match.match_percentage}%
          </text>
          <text
            x="65"
            y="80"
            textAnchor="middle"
            fontFamily="IBM Plex Mono, monospace"
            fontSize="11"
            fill="var(--text-faint)"
          >
            MATCH
          </text>
        </svg>

        <div style={{ flex: 1, minWidth: 220 }}>
          <span className="label" style={{ marginBottom: 4 }}>
            Decoded role
          </span>
          <h3 style={{ fontSize: 22, marginBottom: 10 }}>{decoded.normalized_role}</h3>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <span className={`badge ${tone.badge}`} style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
              <TrendingUp size={13} /> {match.recommendation}
            </span>
            <span
              className="badge"
              style={{
                background: "var(--surface-2)",
                color: "var(--text-dim)",
                display: "inline-flex",
                alignItems: "center",
                gap: 5,
              }}
            >
              <Gauge size={13} /> Confidence: {match.confidence}
            </span>
          </div>

          {/* Linear match bar - quick-glance companion to the ring above */}
          <div
            style={{
              marginTop: 16,
              height: 8,
              borderRadius: 999,
              background: "var(--surface-2)",
              overflow: "hidden",
              maxWidth: 320,
            }}
          >
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${match.match_percentage}%` }}
              transition={{ duration: 0.8, ease: "easeOut", delay: 0.1 }}
              style={{ height: "100%", background: tone.color, borderRadius: 999 }}
            />
          </div>
        </div>
      </div>

      <p style={{ marginTop: 20, color: "var(--text)" }}>{match.reason}</p>

      <hr style={{ border: "none", borderTop: "1px solid var(--border)", margin: "20px 0" }} />

      <p style={{ marginBottom: 16 }}>{decoded.plain_explanation}</p>

      {match.matched_skills?.length > 0 && (
        <div style={{ marginBottom: 16 }}>
          <span className="label" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <CheckCircle2 size={13} color="var(--green)" /> You already have
          </span>
          <div className="tag-row">
            {match.matched_skills.map((s) => (
              <span key={s} className="tag" style={{ borderColor: "var(--green)", color: "var(--green)" }}>
                {s}
              </span>
            ))}
          </div>
        </div>
      )}

      {match.missing_skills?.length > 0 && (
        <div>
          <span className="label" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <XCircle size={13} color="var(--red)" /> Worth building
          </span>
          <div className="tag-row">
            {match.missing_skills.map((s) => (
              <span key={s} className="tag" style={{ borderColor: "var(--red)", color: "var(--red)" }}>
                {s}
              </span>
            ))}
          </div>
        </div>
      )}

      {match.career_path?.length > 0 && (
        <div style={{ marginTop: 24, paddingTop: 20, borderTop: "1px solid var(--border)" }}>
          <span className="label" style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 14 }}>
            <Milestone size={13} /> Typical career path
          </span>
          <div style={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 0 }}>
            {match.career_path.map((stage, i) => (
              <div key={stage} style={{ display: "flex", alignItems: "center" }}>
                <span
                  style={{
                    background: i === 1 ? "var(--accent-soft)" : "var(--surface-2)",
                    border: `1px solid ${i === 1 ? "var(--accent)" : "var(--border)"}`,
                    color: i === 1 ? "var(--accent-2)" : "var(--text-dim)",
                    borderRadius: 999,
                    padding: "7px 14px",
                    fontSize: 13,
                    fontWeight: i === 1 ? 600 : 500,
                    whiteSpace: "nowrap",
                  }}
                >
                  {stage}
                </span>
                {i < match.career_path.length - 1 && (
                  <span style={{ width: 22, height: 1, background: "var(--border)", margin: "0 4px" }} />
                )}
              </div>
            ))}
          </div>
          <p style={{ fontSize: 12, marginTop: 10, color: "var(--text-faint)" }}>
            A typical progression for this role — not a guarantee, just a common pattern to plan around.
          </p>
        </div>
      )}

      {match.learning_resources?.length > 0 && (
        <div style={{ marginTop: 20 }}>
          <span className="label" style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 12 }}>
            <GraduationCap size={13} /> Learning resources for your skill gaps
          </span>
          <div style={{ display: "grid", gap: 8 }}>
            {match.learning_resources.map((res, i) => (
              <a
                key={`${res.skill}-${i}`}
                href={res.url}
                target="_blank"
                rel="noopener noreferrer"
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  gap: 10,
                  background: "var(--surface-2)",
                  border: "1px solid var(--border)",
                  borderRadius: "var(--radius-sm)",
                  padding: "12px 14px",
                  textDecoration: "none",
                  transition: "border-color 0.15s ease",
                }}
                onMouseEnter={(e) => (e.currentTarget.style.borderColor = "var(--accent)")}
                onMouseLeave={(e) => (e.currentTarget.style.borderColor = "var(--border)")}
              >
                <div>
                  <p style={{ fontSize: 14, color: "var(--text)", fontWeight: 500 }}>{res.title}</p>
                  <p style={{ fontSize: 12, marginTop: 2 }}>
                    {res.platform} · for {res.skill}
                  </p>
                </div>
                <ExternalLink size={15} color="var(--text-faint)" style={{ flexShrink: 0 }} />
              </a>
            ))}
          </div>
        </div>
      )}
    </motion.div>
  );
}
