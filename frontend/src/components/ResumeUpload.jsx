import { useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { UploadCloud, FileText, CheckCircle2, XCircle, X } from "lucide-react";
import client from "../api/client";

const ALLOWED_EXTENSIONS = ["pdf", "docx", "txt"];
const MAX_BYTES = 5 * 1024 * 1024;

export default function ResumeUpload({ onExtracted }) {
  const inputRef = useRef(null);
  const [fileName, setFileName] = useState("");
  const [fileSize, setFileSize] = useState(0);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState("idle"); // idle | uploading | done | error
  const [error, setError] = useState("");
  const [dragActive, setDragActive] = useState(false);

  const validate = (file) => {
    const ext = file.name.split(".").pop()?.toLowerCase();
    if (!ext || !ALLOWED_EXTENSIONS.includes(ext)) {
      return "Only PDF, DOCX, or TXT files are supported.";
    }
    if (file.size > MAX_BYTES) {
      return "File is too large. Maximum size is 5MB.";
    }
    return "";
  };

  const reset = () => {
    setFileName("");
    setFileSize(0);
    setProgress(0);
    setStatus("idle");
    setError("");
    onExtracted([]);
    if (inputRef.current) inputRef.current.value = "";
  };

  const handleFile = async (file) => {
    setError("");
    const validationError = validate(file);
    if (validationError) {
      setError(validationError);
      setStatus("error");
      return;
    }

    setFileName(file.name);
    setFileSize(file.size);
    setProgress(0);
    setStatus("uploading");

    const formData = new FormData();
    formData.append("resume", file);

    try {
      const res = await client.post("/skills/from-resume", formData, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (evt) => {
          if (evt.total) {
            setProgress(Math.round((evt.loaded / evt.total) * 100));
          }
        },
      });
      onExtracted(res.data.skills || []);
      setStatus("done");
    } catch (err) {
      setError(err.message);
      setStatus("error");
    }
  };

  const onInputChange = (e) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleFile(file);
  };

  return (
    <div>
      <label className="label">Or upload your resume</label>

      <div
        onDrop={onDrop}
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onClick={() => status !== "uploading" && inputRef.current?.click()}
        role="button"
        tabIndex={0}
        aria-label="Upload resume file"
        onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && inputRef.current?.click()}
        style={{
          border: `1.5px dashed ${dragActive ? "var(--accent)" : "var(--border)"}`,
          borderRadius: "var(--radius-sm)",
          padding: "24px 16px",
          textAlign: "center",
          cursor: status === "uploading" ? "default" : "pointer",
          background: dragActive ? "var(--accent-soft)" : "var(--surface-2)",
          transition: "border-color 0.15s ease, background 0.15s ease",
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={onInputChange}
          style={{ display: "none" }}
          aria-hidden="true"
          tabIndex={-1}
        />

        <AnimatePresence mode="wait">
          {status === "idle" && (
            <motion.div
              key="idle"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}
            >
              <UploadCloud size={26} color="var(--text-faint)" />
              <span style={{ color: "var(--text-dim)", fontSize: 14 }}>
                Drop your resume here, or click to browse
              </span>
              <span style={{ color: "var(--text-faint)", fontSize: 12 }}>PDF, DOCX, or TXT — max 5MB</span>
            </motion.div>
          )}

          {status === "uploading" && (
            <motion.div
              key="uploading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}
            >
              <FileText size={22} color="var(--accent)" />
              <span style={{ color: "var(--text)", fontSize: 14 }}>Extracting skills from {fileName}…</span>
              <div
                style={{
                  width: "100%",
                  maxWidth: 240,
                  height: 6,
                  borderRadius: 999,
                  background: "var(--border)",
                  overflow: "hidden",
                }}
              >
                <motion.div
                  initial={{ width: "0%" }}
                  animate={{ width: `${Math.max(progress, 8)}%` }}
                  transition={{ duration: 0.2 }}
                  style={{ height: "100%", background: "var(--accent)", borderRadius: 999 }}
                />
              </div>
            </motion.div>
          )}

          {status === "done" && (
            <motion.div
              key="done"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0 }}
              transition={{ type: "spring", stiffness: 300, damping: 20 }}
              style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}
            >
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.1, type: "spring", stiffness: 400, damping: 15 }}
              >
                <CheckCircle2 size={26} color="var(--green)" />
              </motion.div>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  background: "var(--surface)",
                  border: "1px solid var(--border)",
                  borderRadius: 999,
                  padding: "6px 12px",
                }}
              >
                <FileText size={14} color="var(--text-dim)" />
                <span style={{ fontSize: 13, color: "var(--text)" }}>{fileName}</span>
                <span style={{ fontSize: 12, color: "var(--text-faint)" }}>{formatBytes(fileSize)}</span>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    reset();
                  }}
                  aria-label="Remove resume"
                  style={{
                    background: "none",
                    border: "none",
                    color: "var(--text-faint)",
                    cursor: "pointer",
                    display: "flex",
                    padding: 2,
                  }}
                >
                  <X size={14} />
                </button>
              </div>
            </motion.div>
          )}

          {status === "error" && (
            <motion.div
              key="error"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}
            >
              <XCircle size={24} color="var(--red)" />
              <span style={{ color: "var(--text-dim)", fontSize: 13 }}>Click or drop a file to try again</span>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {error && <p className="field-error">{error}</p>}
      <p style={{ fontSize: 12, color: "var(--text-faint)", marginTop: 8 }}>
        Your resume is only used to extract skills. It's never stored.
      </p>
    </div>
  );
}

function formatBytes(bytes) {
  if (!bytes) return "";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
