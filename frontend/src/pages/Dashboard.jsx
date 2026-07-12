import { useState, useRef, useEffect } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { ScanSearch, Compass, Sparkles, CheckCircle2 } from "lucide-react";
import client from "../api/client";
import SkillsInput from "../components/SkillsInput";
import ResumeUpload from "../components/ResumeUpload";
import JobDecoder from "../components/JobDecoder";
import MatchResult from "../components/MatchResult";
import RoleSuggestions from "../components/RoleSuggestions";

export default function Dashboard() {
  const [manualSkills, setManualSkills] = useState([]);
  const [resumeSkills, setResumeSkills] = useState([]);

  // Which flow is active - each has its own form + its own result area,
  // so the two results never stack on top of each other on one long page.
  const [activeTab, setActiveTab] = useState("decode"); // "decode" | "suggest"

  const [decodeLoading, setDecodeLoading] = useState(false);
  const [decoded, setDecoded] = useState(null);
  const [match, setMatch] = useState(null);
  const [error, setError] = useState("");

  const [suggestLoading, setSuggestLoading] = useState(false);
  const [suggestions, setSuggestions] = useState(null);
  const [savedToHistory, setSavedToHistory] = useState(false);

  const resultRef = useRef(null);

  // Merge manual + resume skills, deduped, case-insensitive
  const allSkills = mergeSkills(manualSkills, resumeSkills);

  // Auto-scroll to whichever result just appeared, so the person doesn't have
  // to hunt for it further down the page.
  useEffect(() => {
    if ((decoded && match) || suggestions) {
      resultRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [decoded, match, suggestions]);

  const switchTab = (tab) => {
    setActiveTab(tab);
    setError("");
  };

  const handleDecode = async (title, description) => {
    setError("");
    setDecoded(null);
    setMatch(null);
    setSavedToHistory(false);

    if (allSkills.length === 0) {
      setError("Add at least one skill first, so we can check your match.");
      return;
    }

    setDecodeLoading(true);
    try {
      const decodeRes = await client.post("/analyze/decode-job", {
        job_title: title,
        job_description: description,
      });
      const decodedResult = decodeRes.data;
      setDecoded(decodedResult);

      const matchRes = await client.post("/analyze/match", {
        user_skills: allSkills,
        normalized_role: decodedResult.normalized_role,
        required_skills: decodedResult.required_skills,
      });
      setMatch(matchRes.data);

      // Save to history in the background - if this fails, it shouldn't
      // interrupt the result the person is already looking at.
      client
        .post("/history", { job_title: title, decoded: decodedResult, match: matchRes.data })
        .then(() => setSavedToHistory(true))
        .catch(() => {});
    } catch (err) {
      setError(err.message);
    } finally {
      setDecodeLoading(false);
    }
  };

  const handleSuggestRoles = async () => {
    setError("");
    if (allSkills.length === 0) {
      setError("Add at least one skill first.");
      return;
    }
    setSuggestLoading(true);
    setSuggestions(null);
    try {
      const res = await client.post("/analyze/suggest-roles", { user_skills: allSkills });
      setSuggestions(res.data.suggestions);
    } catch (err) {
      setError(err.message);
    } finally {
      setSuggestLoading(false);
    }
  };

  return (
    <div className="container" style={{ paddingTop: 44, paddingBottom: 64 }}>
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
        style={{ marginBottom: 36 }}
      >
        <span className="eyebrow">
          <Sparkles size={12} /> Powered by IBM watsonx.ai
        </span>
        <h1 style={{ fontSize: 34, marginBottom: 10 }}>Decode any job title</h1>
        <p style={{ fontSize: 15.5, maxWidth: 620 }}>
          "Growth Ninja," "Digital Alchemist," "Rockstar Engineer" — paste it in and see what the role
          actually is, what it needs, and whether you're a fit.
        </p>
      </motion.div>

      <motion.section
        className="card"
        style={{ marginBottom: 24 }}
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35, delay: 0.05 }}
      >
        <div className="section-heading">
          <span className="step-badge">1</span>
          <h2 style={{ fontSize: 19 }}>Your skills</h2>
        </div>

        <SkillsInput skills={manualSkills} onChange={setManualSkills} />
        <div style={{ height: 20 }} />
        <ResumeUpload onExtracted={setResumeSkills} />

        {allSkills.length > 0 && (
          <div style={{ marginTop: 20, paddingTop: 18, borderTop: "1px solid var(--border)" }}>
            <span className="label">Combined skill set ({allSkills.length})</span>
            <div className="tag-row">
              {allSkills.map((s) => (
                <span key={s} className="tag">
                  {s}
                </span>
              ))}
            </div>
          </div>
        )}
      </motion.section>

      <motion.section
        className="card"
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35, delay: 0.1 }}
      >
        <div className="section-heading">
          <span className="step-badge">2</span>
          <h2 style={{ fontSize: 19 }}>Check a role</h2>
        </div>

        {/* Segmented control - only one flow's form and result show at a time */}
        <div className="tab-row" role="tablist" aria-label="Role check method">
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "decode"}
            onClick={() => switchTab("decode")}
            className={`tab-btn ${activeTab === "decode" ? "active" : ""}`}
          >
            <ScanSearch size={15} style={{ marginRight: 6, verticalAlign: -3 }} />
            Decode a job
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "suggest"}
            onClick={() => switchTab("suggest")}
            className={`tab-btn ${activeTab === "suggest" ? "active" : ""}`}
          >
            <Compass size={15} style={{ marginRight: 6, verticalAlign: -3 }} />
            Suggest roles for me
          </button>
        </div>

        {activeTab === "decode" && <JobDecoder onDecode={handleDecode} loading={decodeLoading} />}

        {activeTab === "suggest" && (
          <div>
            <p style={{ marginBottom: 16 }}>
              No specific job in mind? We'll match your skill set against common role profiles instead.
            </p>
            <motion.button
              type="button"
              className="btn btn-primary btn-block"
              onClick={handleSuggestRoles}
              disabled={suggestLoading}
              whileTap={{ scale: 0.98 }}
            >
              {suggestLoading ? (
                <>
                  <span className="spinner" /> Finding roles…
                </>
              ) : (
                <>
                  <Compass size={17} /> Suggest roles that fit my skills
                </>
              )}
            </motion.button>
          </div>
        )}

        {error && (
          <div className="banner-error" style={{ marginTop: 18 }} role="alert">
            {error}
          </div>
        )}

        {/* Result area - scoped to this section, right under the tab that produced it */}
        <div ref={resultRef}>
          {activeTab === "decode" && decoded && match && (
            <>
              <MatchResult decoded={decoded} match={match} />
              {savedToHistory && (
                <p style={{ fontSize: 13, marginTop: 10, display: "flex", alignItems: "center", gap: 6 }}>
                  <CheckCircle2 size={14} color="var(--green)" /> Saved to your{" "}
                  <Link to="/history" style={{ color: "var(--accent-2)" }}>
                    history
                  </Link>
                </p>
              )}
            </>
          )}

          {activeTab === "suggest" && suggestions && (
            <div style={{ marginTop: 24 }}>
              <h3 style={{ fontSize: 16, marginBottom: 14 }}>Roles that fit your skills</h3>
              <RoleSuggestions suggestions={suggestions} />
            </div>
          )}
        </div>
      </motion.section>
    </div>
  );
}

function mergeSkills(a, b) {
  const seen = new Set();
  const merged = [];
  for (const skill of [...a, ...b]) {
    const key = skill.toLowerCase();
    if (!seen.has(key)) {
      seen.add(key);
      merged.push(skill);
    }
  }
  return merged;
}
