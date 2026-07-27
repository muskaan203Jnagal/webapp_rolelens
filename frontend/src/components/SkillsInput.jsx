import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, X, Sparkles } from "lucide-react";
import client from "../api/client";

const MAX_SKILL_LENGTH = 60;
const MAX_SKILLS = 40;

export default function SkillsInput({ skills, onChange }) {
  const [draft, setDraft] = useState("");
  const [error, setError] = useState("");
  const [catalog, setCatalog] = useState([]);
  const [suggestionsOpen, setSuggestionsOpen] = useState(false);
  const wrapperRef = useRef(null);

  // Small static reference list - fetched once, filtered client-side as the
  // person types. No network call per keystroke.
  useEffect(() => {
    client
      .get("/skills/catalog")
      .then((res) => setCatalog(res.data.skills || []))
      .catch(() => {});
  }, []);

  useEffect(() => {
    function handleClickOutside(e) {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setSuggestionsOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const suggestions =
    draft.trim().length > 0
      ? catalog
          .filter(
            (s) =>
              s.toLowerCase().includes(draft.trim().toLowerCase()) &&
              !skills.some((existing) => existing.toLowerCase() === s.toLowerCase())
          )
          .slice(0, 6)
      : [];

  const commitSkill = (value) => {
    const trimmed = value.trim();
    if (!trimmed) return;

    if (trimmed.length > MAX_SKILL_LENGTH) {
      setError(`Keep each skill under ${MAX_SKILL_LENGTH} characters.`);
      return;
    }
    if (skills.length >= MAX_SKILLS) {
      setError(`You can add up to ${MAX_SKILLS} skills.`);
      return;
    }
    if (skills.some((s) => s.toLowerCase() === trimmed.toLowerCase())) {
      setError(`"${trimmed}" is already on your list.`);
      setDraft("");
      return;
    }

    setError("");
    onChange([...skills, trimmed]);
    setDraft("");
    setSuggestionsOpen(false);
  };

  const removeSkill = (skill) => {
    onChange(skills.filter((s) => s !== skill));
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      commitSkill(draft);
    } else if (e.key === "Escape") {
      setSuggestionsOpen(false);
    }
  };

  return (
    <div ref={wrapperRef}>
      <label className="label" htmlFor="skill-input">
        Add skills manually
      </label>
      <div style={{ position: "relative" }}>
        <div style={{ display: "flex", gap: 8, marginBottom: skills.length ? 12 : 0 }}>
          <input
            id="skill-input"
            type="text"
            placeholder="Type a skill and press Enter — e.g. Python, SQL, Figma, Communication"
            value={draft}
            onChange={(e) => {
              setDraft(e.target.value);
              setSuggestionsOpen(true);
              if (error) setError("");
            }}
            onFocus={() => setSuggestionsOpen(true)}
            onKeyDown={handleKeyDown}
            aria-invalid={Boolean(error)}
            aria-describedby={error ? "skill-error" : undefined}
            autoComplete="off"
          />
          <motion.button
            type="button"
            className="btn btn-ghost"
            onClick={() => commitSkill(draft)}
            disabled={!draft.trim()}
            whileTap={{ scale: 0.96 }}
            style={{ flexShrink: 0, gap: 6 }}
          >
            <Plus size={16} /> Add
          </motion.button>
        </div>

        <AnimatePresence>
          {suggestionsOpen && suggestions.length > 0 && (
            <motion.div
              initial={{ opacity: 0, y: -4 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -4 }}
              transition={{ duration: 0.12 }}
              style={{
                position: "absolute",
                top: "calc(100% + 4px)",
                left: 0,
                right: 90,
                background: "var(--surface-raised)",
                border: "1px solid var(--border)",
                borderRadius: "var(--radius-sm)",
                boxShadow: "var(--shadow)",
                overflow: "hidden",
                zIndex: 5,
              }}
              role="listbox"
            >
              {suggestions.map((s) => (
                <button
                  type="button"
                  key={s}
                  role="option"
                  onClick={() => commitSkill(s)}
                  style={{
                    display: "block",
                    width: "100%",
                    textAlign: "left",
                    background: "none",
                    border: "none",
                    color: "var(--text)",
                    padding: "10px 14px",
                    fontSize: 14,
                    cursor: "pointer",
                  }}
                  onMouseEnter={(e) => (e.currentTarget.style.background = "var(--surface-2)")}
                  onMouseLeave={(e) => (e.currentTarget.style.background = "none")}
                >
                  {s}
                </button>
              ))}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {error && (
        <p id="skill-error" className="field-error">
          {error}
        </p>
      )}

      {skills.length > 0 ? (
        <div className="tag-row">
          <AnimatePresence initial={false}>
            {skills.map((skill) => (
              <motion.span
                className="tag"
                key={skill}
                layout
                initial={{ opacity: 0, scale: 0.8, y: -4 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.8 }}
                transition={{ duration: 0.15 }}
              >
                {skill}
                <button type="button" onClick={() => removeSkill(skill)} aria-label={`Remove ${skill}`}>
                  <X size={13} />
                </button>
              </motion.span>
            ))}
          </AnimatePresence>
        </div>
      ) : (
        <p
          style={{
            display: "flex",
            alignItems: "center",
            gap: 6,
            fontSize: 13,
            color: "var(--text-faint)",
            marginTop: 6,
          }}
        >
          <Sparkles size={14} /> No skills added yet — type one above or upload your resume below.
        </p>
      )}
    </div>
  );
}
