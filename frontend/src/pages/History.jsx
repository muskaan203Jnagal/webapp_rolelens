import { useState, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Trash2, FileDown, ChevronLeft, Clock, Inbox } from "lucide-react";
import client from "../api/client";
import MatchResult from "../components/MatchResult";

const TONE_COLOR = (score) => {
  if (score >= 70) return "var(--green)";
  if (score >= 40) return "var(--amber)";
  return "var(--red)";
};

export default function History() {
  const [items, setItems] = useState(null); // null = loading
  const [error, setError] = useState("");
  const [selectedId, setSelectedId] = useState(null);
  const [detail, setDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  const [downloadingId, setDownloadingId] = useState(null);

  const loadList = useCallback(() => {
    setError("");
    client
      .get("/history")
      .then((res) => setItems(res.data.history))
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    loadList();
  }, [loadList]);

  const openDetail = async (id) => {
    setSelectedId(id);
    setDetail(null);
    setDetailLoading(true);
    setError("");
    try {
      const res = await client.get(`/history/${id}`);
      setDetail(res.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setDetailLoading(false);
    }
  };

  const closeDetail = () => {
    setSelectedId(null);
    setDetail(null);
  };

  const handleDelete = async (id, e) => {
    e?.stopPropagation();
    setDeletingId(id);
    setError("");
    try {
      await client.delete(`/history/${id}`);
      setItems((prev) => prev.filter((item) => item.id !== id));
      if (selectedId === id) closeDetail();
    } catch (err) {
      setError(err.message);
    } finally {
      setDeletingId(null);
    }
  };

  const handleDownload = async (id, e) => {
    e?.stopPropagation();
    setDownloadingId(id);
    setError("");
    try {
      const res = await client.get(`/history/${id}/pdf`, { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
      const link = document.createElement("a");
      link.href = url;
      link.download = `rolelens-analysis-${id}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError("Could not download the PDF. Please try again.");
    } finally {
      setDownloadingId(null);
    }
  };

  return (
    <div className="container" style={{ paddingTop: 44, paddingBottom: 64 }}>
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}>
        <h1 style={{ fontSize: 30, marginBottom: 8 }}>Match history</h1>
        <p style={{ marginBottom: 28 }}>Every job you've decoded and matched against your skills, saved automatically.</p>
      </motion.div>

      {error && (
        <div className="banner-error" style={{ marginBottom: 20 }} role="alert">
          {error}
        </div>
      )}

      <AnimatePresence mode="wait">
        {selectedId ? (
          <motion.div key="detail" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={closeDetail}
              style={{ marginBottom: 18, padding: "8px 16px" }}
            >
              <ChevronLeft size={16} /> Back to history
            </button>

            {detailLoading && (
              <div className="empty-state">
                <span className="spinner" style={{ marginRight: 8 }} />
                Loading analysis…
              </div>
            )}

            {detail && (
              <>
                <MatchResult
                  decoded={{
                    normalized_role: detail.normalized_role,
                    plain_explanation: detail.plain_explanation,
                    required_skills: detail.required_skills,
                  }}
                  match={{
                    match_percentage: detail.match_percentage,
                    matched_skills: detail.matched_skills,
                    missing_skills: detail.missing_skills,
                    recommendation: detail.recommendation,
                    confidence: detail.confidence,
                    reason: detail.reason,
                    career_path: detail.career_path,
                    learning_resources: detail.learning_resources,
                  }}
                />
                <div style={{ display: "flex", gap: 10, marginTop: 20 }}>
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={(e) => handleDownload(detail.id, e)}
                    disabled={downloadingId === detail.id}
                  >
                    {downloadingId === detail.id ? (
                      <span className="spinner" />
                    ) : (
                      <>
                        <FileDown size={16} /> Download PDF
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    className="btn btn-ghost"
                    onClick={(e) => handleDelete(detail.id, e)}
                    disabled={deletingId === detail.id}
                    style={{ color: "var(--red)" }}
                  >
                    {deletingId === detail.id ? <span className="spinner" /> : <Trash2 size={16} />}
                    Delete
                  </button>
                </div>
              </>
            )}
          </motion.div>
        ) : (
          <motion.div key="list" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            {items === null && (
              <div className="empty-state">
                <span className="spinner" style={{ marginRight: 8 }} />
                Loading history…
              </div>
            )}

            {items?.length === 0 && (
              <div className="empty-state">
                <Inbox size={22} style={{ marginBottom: 8, opacity: 0.6 }} />
                <div>No saved analyses yet — decode a job on the dashboard and it'll show up here.</div>
              </div>
            )}

            <div style={{ display: "grid", gap: 12 }}>
              {items?.map((item, i) => (
                <motion.div
                  key={item.id}
                  role="button"
                  tabIndex={0}
                  onClick={() => openDetail(item.id)}
                  onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && openDetail(item.id)}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.25, delay: Math.min(i * 0.04, 0.3) }}
                  whileHover={{ y: -2 }}
                  className="card"
                  style={{
                    textAlign: "left",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 16,
                    flexWrap: "wrap",
                    cursor: "pointer",
                    padding: 20,
                  }}
                >
                  <div style={{ minWidth: 200 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
                      <span
                        style={{
                          width: 10,
                          height: 10,
                          borderRadius: "50%",
                          background: TONE_COLOR(item.match_percentage),
                          flexShrink: 0,
                        }}
                      />
                      <h4 style={{ fontSize: 16 }}>{item.job_title}</h4>
                    </div>
                    <p style={{ fontSize: 13 }}>
                      Decoded as <strong style={{ color: "var(--text)" }}>{item.normalized_role}</strong>
                    </p>
                    <p
                      style={{
                        fontSize: 12,
                        color: "var(--text-faint)",
                        marginTop: 6,
                        display: "flex",
                        alignItems: "center",
                        gap: 5,
                      }}
                    >
                      <Clock size={12} /> {formatDate(item.created_at)}
                    </p>
                  </div>

                  <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                    <span
                      style={{
                        fontFamily: "var(--font-display)",
                        fontSize: 22,
                        fontWeight: 700,
                        color: TONE_COLOR(item.match_percentage),
                      }}
                    >
                      {item.match_percentage}%
                    </span>
                    <button
                      type="button"
                      className="btn btn-ghost"
                      onClick={(e) => handleDownload(item.id, e)}
                      style={{ padding: 10, width: 38, height: 38 }}
                      aria-label="Download PDF"
                    >
                      {downloadingId === item.id ? <span className="spinner" /> : <FileDown size={16} />}
                    </button>
                    <button
                      type="button"
                      className="btn btn-ghost"
                      onClick={(e) => handleDelete(item.id, e)}
                      style={{ padding: 10, width: 38, height: 38, color: "var(--red)" }}
                      aria-label="Delete analysis"
                    >
                      {deletingId === item.id ? <span className="spinner" /> : <Trash2 size={16} />}
                    </button>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

function formatDate(isoString) {
  const date = new Date(isoString);
  return date.toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" }) +
    " · " +
    date.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
}
