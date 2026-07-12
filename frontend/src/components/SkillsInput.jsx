import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, X, Sparkles } from "lucide-react";

const MAX_SKILL_LENGTH = 60;
const MAX_SKILLS = 40;

export default function SkillsInput({ skills, onChange }) {
  const [draft, setDraft] = useState("");
  const [error, setError] = useState("");

  const addSkill = () => {
    const value = draft.trim();
    if (!value) return;

    if (value.length > MAX_SKILL_LENGTH) {
      setError(`Keep each skill under ${MAX_SKILL_LENGTH} characters.`);
      return;
    }
    if (skills.length >= MAX_SKILLS) {
      setError(`You can add up to ${MAX_SKILLS} skills.`);
      return;
    }
    if (skills.some((s) => s.toLowerCase() === value.toLowerCase())) {
      setError(`"${value}" is already on your list.`);
      setDraft("");
      return;
    }

    setError("");
    onChange([...skills, value]);
    setDraft("");
  };

  const removeSkill = (skill) => {
    onChange(skills.filter((s) => s !== skill));
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      addSkill();
    }
  };

  return (
    <div>
      <label className="label" htmlFor="skill-input">
        Add skills manually
      </label>
      <div style={{ display: "flex", gap: 8, marginBottom: skills.length ? 12 : 0 }}>
        <input
          id="skill-input"
          type="text"
          placeholder="Type a skill and press Enter — e.g. Python, SQL, Figma, Communication"
          value={draft}
          onChange={(e) => {
            setDraft(e.target.value);
            if (error) setError("");
          }}
          onKeyDown={handleKeyDown}
          aria-invalid={Boolean(error)}
          aria-describedby={error ? "skill-error" : undefined}
        />
        <motion.button
          type="button"
          className="btn btn-ghost"
          onClick={addSkill}
          disabled={!draft.trim()}
          whileTap={{ scale: 0.96 }}
          style={{ flexShrink: 0, gap: 6 }}
        >
          <Plus size={16} /> Add
        </motion.button>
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
