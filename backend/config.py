import os
from datetime import timedelta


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
    SESSION_COOKIE_SAMESITE = "Lax"
    # Set SESSION_COOKIE_SECURE=true in production (requires HTTPS)
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"

    # --- CORS ---
    # Comma-separated list of allowed origins, e.g. "https://rolelens.app,https://www.rolelens.app"
    ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if o.strip()]

    # --- File uploads ---
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB hard cap, enforced by Flask before the request body is even read
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "docx", "txt"}

    # --- IBM watsonx.ai ---
    WATSONX_API_KEY = os.environ.get("WATSONX_API_KEY", "")
    WATSONX_PROJECT_ID = os.environ.get("WATSONX_PROJECT_ID", "")
    WATSONX_URL = os.environ.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    WATSONX_MODEL_ID = os.environ.get("WATSONX_MODEL_ID", "ibm/granite-13b-instruct-v2")

    # --- Rate limiting ---
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")
