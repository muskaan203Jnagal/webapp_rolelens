import { useState } from "react";
import { motion } from "framer-motion";
import { ScanSearch, Loader2 } from "lucide-react";

const TITLE_MAX = 200;
const DESC_MAX = 6000;

export default function JobDecoder({ onDecode, loading }) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [touched, setTouched] = useState(false);

  const titleError = touched && !title.trim() ? "Job title is required." : "";
  const descError = touched && !description.trim() ? "Job description is required." : "";

  const handleSubmit = (e) => {
    e.preventDefault();
    setTouched(true);
    if (!title.trim() || !description.trim()) return;
    onDecode(title.trim(), description.trim());
  };

  return (
    <form onSubmit={handleSubmit}>
      <div style={{ marginBottom: 18 }}>
        <label className="label" htmlFor="job-title">
          Job title
        </label>
        <input
          id="job-title"
          type="text"
          placeholder='e.g. "Growth Ninja" or "Digital Alchemist"'
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          maxLength={TITLE_MAX}
          aria-invalid={Boolean(titleError)}
          aria-describedby={titleError ? "job-title-error" : undefined}
        />
        {titleError && (
          <p id="job-title-error" className="field-error">
            {titleError}
          </p>
        )}
      </div>

      <div style={{ marginBottom: 18 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <label className="label" htmlFor="job-desc">
            Job description
          </label>
          <span style={{ fontSize: 11, color: "var(--text-faint)", fontFamily: "var(--font-mono)" }}>
            {description.length}/{DESC_MAX}
          </span>
        </div>
        <textarea
          id="job-desc"
          placeholder="Paste the full job description here…"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          maxLength={DESC_MAX}
          aria-invalid={Boolean(descError)}
          aria-describedby={descError ? "job-desc-error" : undefined}
        />
        {descError && (
          <p id="job-desc-error" className="field-error">
            {descError}
          </p>
        )}
      </div>

      <motion.button
        type="submit"
        className="btn btn-primary btn-block"
        disabled={loading}
        whileTap={{ scale: 0.98 }}
      >
        {loading ? (
          <>
            <Loader2 size={17} className="spin-icon" /> Decoding…
          </>
        ) : (
          <>
            <ScanSearch size={17} /> Decode & match
          </>
        )}
      </motion.button>
    </form>
  );
}
