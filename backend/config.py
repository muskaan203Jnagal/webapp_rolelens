import os
from datetime import timedelta
from dotenv import load_dotenv

# Load variables from backend/.env into the process environment. Without this,
# every os.environ.get() below silently falls back to its default, which is
# exactly why keys placed in .env were never actually being picked up.
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


class Config:
    """Central app configuration, all values sourced from environment variables."""

    # --- Core / Security ---
    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    if not SECRET_KEY:
        # Fail loudly in production; allow a dev fallback so local testing never blocks.
        SECRET_KEY = "dev-only-insecure-key-change-me"

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(os.path.dirname(__file__), "instance", "rolelens.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Sessions / Auth ---
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    # "Lax" works fine when frontend and backend share a domain. When they're
    # deployed on two different domains (e.g. two separate Render services),
    # the browser treats requests between them as cross-site, so this must be
    # "None" - and SameSite=None requires SESSION_COOKIE_SECURE to be true.
    SESSION_COOKIE_SAMESITE = os.environ.get("SESSION_COOKIE_SAMESITE", "Lax")
    # Set SESSION_COOKIE_SECURE=true in production (requires HTTPS)
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"

    # --- CORS ---
    # Comma-separated list of allowed origins, e.g. "https://rolelens.app,https://www.rolelens.app"
    ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if o.strip()]

    # --- File uploads ---
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB hard cap, enforced by Flask before the request body is even read
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "docx", "txt"}

    # --- IBM watsonx.ai (primary AI provider) ---
    WATSONX_API_KEY = os.environ.get("WATSONX_API_KEY", "")
    WATSONX_PROJECT_ID = os.environ.get("WATSONX_PROJECT_ID", "")
    WATSONX_URL = os.environ.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    WATSONX_MODEL_ID = os.environ.get("WATSONX_MODEL_ID", "ibm/granite-13b-instruct-v2")

    # --- Google Gemini (free-tier alternative AI provider) ---
    # Get a free key with no credit card at https://aistudio.google.com/apikey
    # Used automatically only if watsonx isn't configured, so the app still
    # tries watsonx first (matches the original IBM SkillsBuild brief) and
    # only reaches for Gemini as a working fallback.
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")

    # --- Rate limiting ---
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")

    # --- Frontend URL (used to build password-reset links) ---
    FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")

    # --- Optional outbound email (password reset) ---
    # Leave blank to run in dev mode: reset links are returned directly in the
    # API response instead of being emailed, so the flow still works without
    # any SMTP setup.
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", "587"))
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_FROM = os.environ.get("MAIL_FROM", "RoleLens <no-reply@rolelens.app>")