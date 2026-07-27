import { useState } from "react";
import { motion } from "framer-motion";
import { GitCompare, Loader2 } from "lucide-react";
import client from "../api/client";
import MatchResult from "./MatchResult";

const EMPTY_JOB = { title: "", description: "" };

export default function CompareJobs({ userSkills }) {
  const [jobA, setJobA] = useState(EMPTY_JOB);
  const [jobB, setJobB] = useState(EMPTY_JOB);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [resultA, setResultA] = useState(null);
  const [resultB, setResultB] = useState(null);
  const [touched, setTouched] = useState(false);

  const runOne = async (job) => {
    const decodeRes = await client.post("/analyze/decode-job", {
      job_title: job.title.trim(),
      job_description: job.description.trim(),
    });
    const decoded = decodeRes.data;
    const matchRes = await client.post("/analyze/match", {
      user_skills: userSkills,
      normalized_role: decoded.normalized_role,
      required_skills: decoded.required_skills,
    });
    return { decoded, match: matchRes.data };
  };

  const handleCompare = async (e) => {
    e.preventDefault();
    setTouched(true);
    setError("");

    if (userSkills.length === 0) {
      setError("Add at least one skill first, so we can compare your match against both jobs.");
      return;
    }
    if (!jobA.title.trim() || !jobA.description.trim() || !jobB.title.trim() || !jobB.description.trim()) {
      return;
    }

    setLoading(true);
    setResultA(null);
    setResultB(null);
    try {
      const [a, b] = await Promise.all([runOne(jobA), runOne(jobB)]);
      setResultA(a);
      setResultB(b);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <form onSubmit={handleCompare}>
        <div className="compare-grid">
          <JobColumn label="Job A" job={jobA} onChange={setJobA} touched={touched} />
          <JobColumn label="Job B" job={jobB} onChange={setJobB} touched={touched} />
        </div>

        <motion.button
          type="submit"
          className="btn btn-primary btn-block"
          disabled={loading}
          whileTap={{ scale: 0.98 }}
          style={{ marginTop: 18 }}
        >
          {loading ? (
            <>
              <Loader2 size={17} className="spin-icon" /> Comparing…
            </>
          ) : (
            <>
              <GitCompare size={17} /> Compare both
            </>
          )}
        </motion.button>
      </form>

      {error && (
        <div className="banner-error" style={{ marginTop: 18 }} role="alert">
          {error}
        </div>
      )}

      {resultA && resultB && (
        <div className="compare-grid" style={{ marginTop: 24 }}>
          <MatchResult decoded={resultA.decoded} match={resultA.match} />
          <MatchResult decoded={resultB.decoded} match={resultB.match} />
        </div>
      )}
    </div>
  );
}

function JobColumn({ label, job, onChange, touched }) {
  const titleError = touched && !job.title.trim() ? "Required." : "";
  const descError = touched && !job.description.trim() ? "Required." : "";

  return (
    <div>
      <span className="label">{label}</span>
      <div style={{ marginBottom: 12 }}>
        <input
          type="text"
          placeholder="Job title"
          value={job.title}
          onChange={(e) => onChange({ ...job, title: e.target.value })}
          maxLength={200}
        />
        {titleError && <p className="field-error">{titleError}</p>}
      </div>
      <div>
        <textarea
          placeholder="Job description"
          value={job.description}
          onChange={(e) => onChange({ ...job, description: e.target.value })}
          maxLength={6000}
          style={{ minHeight: 100 }}
        />
        {descError && <p className="field-error">{descError}</p>}
      </div>
    </div>
  );
}
