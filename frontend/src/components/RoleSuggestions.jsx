import { motion } from "framer-motion";
import { Compass } from "lucide-react";

export default function RoleSuggestions({ suggestions }) {
  if (!suggestions?.length) {
    return (
      <div className="empty-state">
        <Compass size={20} style={{ marginBottom: 8, opacity: 0.6 }} />
        <div>No strong role matches yet — add a few more skills and try again.</div>
      </div>
    );
  }

  return (
    <div style={{ display: "grid", gap: 12 }}>
      {suggestions.map((s, i) => (
        <motion.div
          key={s.role}
          className="card"
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: i * 0.05, ease: "easeOut" }}
          whileHover={{ y: -2 }}
          style={{
            padding: 20,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 12,
            flexWrap: "wrap",
          }}
        >
          <div>
            <h4 style={{ fontSize: 16, marginBottom: 8 }}>{s.role}</h4>
            <div className="tag-row">
              {s.matched_skills.map((skill) => (
                <span key={skill} className="tag" style={{ fontSize: 12 }}>
                  {skill}
                </span>
              ))}
            </div>
          </div>
          <span
            style={{
              fontFamily: "var(--font-display)",
              fontSize: 24,
              fontWeight: 700,
              color: "var(--accent-2)",
              flexShrink: 0,
            }}
          >
            {s.match_percentage}%
          </span>
        </motion.div>
      ))}
    </div>
  );
}
