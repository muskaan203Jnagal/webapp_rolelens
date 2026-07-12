# RoleLens

Decode confusing job titles, extract skills from a resume or type them in, and get an
instant, honest match verdict against any job posting.

Rebuilt as a standalone web app (React + Flask) after the original Chrome-extension
version was rejected as a final project format. Same core idea, full production shape.

---

## 1. Project structure

```
rolelens/
├── backend/                 Flask API
│   ├── app.py                Application factory: extensions, CORS, blueprints, error handlers
│   ├── config.py              All settings, sourced from environment variables
│   ├── extensions.py          Shared SQLAlchemy / Flask-Login / Flask-Limiter instances
│   ├── models.py               User model (auth)
│   ├── routes/
│   │   ├── auth.py              /api/auth  — register, login, logout, current user
│   │   ├── skills.py            /api/skills — resume upload + skill extraction, merge
│   │   └── analyze.py           /api/analyze — job decode, skill match, role suggestions
│   ├── utils/
│   │   ├── watsonx.py            IBM watsonx.ai calls + rule-based mock fallback for all 3 AI tasks
│   │   ├── resume_parser.py      PDF/DOCX/TXT text extraction (in-memory only, never saved)
│   │   └── security.py           Input sanitization, email/password/file validation
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/                 React app (Vite)
    ├── src/
    │   ├── api/client.js          Axios instance (session cookies, error normalization)
    │   ├── context/AuthContext.jsx Session state (login/register/logout, current user)
    │   ├── components/
    │   │   ├── Navbar.jsx
    │   │   ├── ProtectedRoute.jsx
    │   │   ├── SkillsInput.jsx      Manual skill tags
    │   │   ├── ResumeUpload.jsx     Drag/drop or click resume upload
    │   │   ├── JobDecoder.jsx       Job title + description form
    │   │   ├── MatchResult.jsx      Aperture-ring match score, verdict, skill gaps
    │   │   └── RoleSuggestions.jsx  Stretch feature: suggested roles for your skills
    │   └── pages/
    │       ├── Login.jsx
    │       ├── Register.jsx
    │       └── Dashboard.jsx        Wires everything together
    └── package.json
```

---

## 2. How each feature maps to the code

| Feature | Frontend | Backend |
|---|---|---|
| Skills input (manual + resume, merged) | `SkillsInput.jsx`, `ResumeUpload.jsx`, `Dashboard.jsx` (`mergeSkills`) | `routes/skills.py`, `utils/resume_parser.py`, `utils/watsonx.py::extract_skills_from_text` |
| Job decoder | `JobDecoder.jsx` | `routes/analyze.py::decode_job`, `utils/watsonx.py::decode_job_title` |
| Skill match analysis | `MatchResult.jsx` | `routes/analyze.py::match`, `utils/watsonx.py::analyze_match` + `_score_match` (deterministic scoring — the LLM only writes the one-line reason, so the % never drifts between runs) |
| Role suggestions (stretch) | `RoleSuggestions.jsx` | `routes/analyze.py::suggest_roles`, `utils/watsonx.py::suggest_roles_for_skills` |
| Accounts | `Login.jsx`, `Register.jsx`, `AuthContext.jsx` | `routes/auth.py`, `models.py`, Flask-Login sessions |

---

## 3. Run it locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Open .env and set SECRET_KEY at minimum. Leave WATSONX_* blank to run on the
# built-in mock — the app works fully end-to-end without any AI credentials.

python app.py
```

Backend runs at `http://localhost:5000`. A SQLite file is created automatically at
`backend/instance/rolelens.db` on first run — no manual DB setup needed.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` and proxies `/api/*` to the Flask backend
(see `vite.config.js`), so no CORS config is needed for local dev.

### Configuring watsonx.ai (optional)

1. Get an IBM Cloud API key and a watsonx.ai project ID.
2. In `backend/.env`, set `WATSONX_API_KEY` and `WATSONX_PROJECT_ID`.
3. Restart the backend. Every AI call now tries watsonx.ai first and silently falls
   back to the mock if the call fails for any reason (bad key, network issue, rate
   limit) — the app never crashes or blocks on a missing/broken AI connection.

---

## 4. Why no-login was reconsidered → accounts included

Originally a no-login flow would have been simpler, but accounts were added because:
resume-derived skills and past job-match history are the kind of thing a real user
would want to return to across sessions, and it maps directly to what an evaluator
would expect from a "production-ready" app. Auth uses server-side sessions via
Flask-Login (httpOnly cookie), not JWT in localStorage — this avoids exposing the
session token to any XSS that might slip through, which matters more here than the
statelessness JWT would buy us for a small app like this.

---

## 5. Security measures implemented

- All free-text input (job title, description, skill tags, name) is sanitized with
  `bleach` before use or storage — no raw HTML/script survives.
- Resume files are validated by extension **and** size (5MB) on both the client and
  the server (`MAX_CONTENT_LENGTH` rejects oversized bodies before Flask even reads
  them). Files are parsed entirely in memory and never written to disk.
- Passwords are hashed with Werkzeug's `generate_password_hash` (never stored or
  logged in plaintext).
- Sessions are httpOnly, `SameSite=Lax` cookies — not accessible to JS, not sent
  cross-site.
- CORS is restricted to an explicit `ALLOWED_ORIGINS` allow-list — never `*`.
- `/api/skills/from-resume`, `/api/analyze/*`, and `/api/auth/register|login` are
  all rate-limited (Flask-Limiter) to blunt abuse and brute-forcing.
- A single catch-all error handler logs full exceptions server-side but only ever
  returns a generic `{"error": "..."}` message to the client — no stack traces leak.
- API keys live only in `backend/.env` (gitignored), read server-side; the frontend
  never sees or calls watsonx.ai directly.

---

## 6. Suggested additions (not built, to keep scope reliable)

- **Match history** — store each decode+match result per user so they can revisit
  past analyses. Skipped for now since it adds a second data model and migration
  surface; worth adding once the core flow is validated with real users.
- **PDF/DOCX export of a match result** — useful for evaluators/portfolios; a clean
  follow-up once the core 3 features are stable.
- **Rate-limit storage on Redis** instead of in-memory, only needed once this runs
  on more than one server instance.
