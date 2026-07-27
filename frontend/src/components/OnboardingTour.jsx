import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Tags, ScanSearch, History, X, ArrowRight } from "lucide-react";

const STORAGE_KEY = "rolelens_onboarded";

const STEPS = [
  {
    icon: Tags,
    title: "Add your skills",
    body: "Type them in manually or drop your resume in — we'll pull the skills out for you automatically.",
  },
  {
    icon: ScanSearch,
    title: "Decode a confusing job title",
    body: 'Paste a title like "Growth Ninja" plus the description, and see what the role actually is and whether you\'re a fit.',
  },
  {
    icon: History,
    title: "Everything gets saved",
    body: "Every analysis lands in your History automatically — revisit it anytime, or download it as a PDF.",
  },
];

export default function OnboardingTour() {
  const [visible, setVisible] = useState(false);
  const [step, setStep] = useState(0);

  useEffect(() => {
    try {
      if (!localStorage.getItem(STORAGE_KEY)) {
        setVisible(true);
      }
    } catch {
      // localStorage can be unavailable (privacy mode etc) - just skip the tour
    }
  }, []);

  const dismiss = () => {
    setVisible(false);
    try {
      localStorage.setItem(STORAGE_KEY, "true");
    } catch {
      // non-fatal if storage isn't available
    }
  };

  const next = () => {
    if (step < STEPS.length - 1) {
      setStep((s) => s + 1);
    } else {
      dismiss();
    }
  };

  if (!visible) return null;

  const current = STEPS[step];
  const Icon = current.icon;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        style={{
          position: "fixed",
          inset: 0,
          background: "rgba(10,11,14,0.6)",
          backdropFilter: "blur(3px)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 100,
          padding: 20,
        }}
        onClick={dismiss}
      >
        <motion.div
          initial={{ opacity: 0, y: 16, scale: 0.96 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 10, scale: 0.97 }}
          transition={{ type: "spring", stiffness: 300, damping: 26 }}
          onClick={(e) => e.stopPropagation()}
          className="card"
          role="dialog"
          aria-modal="true"
          aria-labelledby="onboarding-title"
          style={{ maxWidth: 420, width: "100%", position: "relative" }}
        >
          <button
            type="button"
            onClick={dismiss}
            aria-label="Skip tour"
            style={{
              position: "absolute",
              top: 16,
              right: 16,
              background: "none",
              border: "none",
              color: "var(--text-faint)",
              cursor: "pointer",
              padding: 4,
              display: "flex",
            }}
          >
            <X size={18} />
          </button>

          <div
            style={{
              width: 46,
              height: 46,
              borderRadius: 12,
              background: "var(--accent-soft)",
              border: "1px solid var(--accent)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              marginBottom: 18,
              color: "var(--accent-2)",
            }}
          >
            <Icon size={22} />
          </div>

          <h2 id="onboarding-title" style={{ fontSize: 20, marginBottom: 10 }}>
            {current.title}
          </h2>
          <p style={{ marginBottom: 24, fontSize: 14.5 }}>{current.body}</p>

          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <div style={{ display: "flex", gap: 6 }}>
              {STEPS.map((_, i) => (
                <span
                  key={i}
                  style={{
                    width: 6,
                    height: 6,
                    borderRadius: "50%",
                    background: i === step ? "var(--accent)" : "var(--border)",
                    transition: "background 0.2s ease",
                  }}
                />
              ))}
            </div>
            <button type="button" className="btn btn-primary" onClick={next} style={{ padding: "9px 18px" }}>
              {step < STEPS.length - 1 ? (
                <>
                  Next <ArrowRight size={15} />
                </>
              ) : (
                "Get started"
              )}
            </button>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}
