import hashlib
import secrets
from datetime import datetime, timedelta

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user

from extensions import db, limiter
from models import User, PasswordResetToken
from utils.security import clean_text, is_valid_email, is_valid_password
from utils.email import send_password_reset_email

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

RESET_TOKEN_TTL_MINUTES = 30


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@auth_bp.post("/register")
@limiter.limit("10 per hour")
def register():
    data = request.get_json(silent=True) or {}
    name = clean_text(data.get("name", ""), max_len=120)
    email = clean_text(data.get("email", ""), max_len=255).lower()
    password = data.get("password", "")

    if not name:
        return jsonify({"error": "Name is required."}), 400
    if not is_valid_email(email):
        return jsonify({"error": "Enter a valid email address."}), 400
    valid_pw, pw_error = is_valid_password(password)
    if not valid_pw:
        return jsonify({"error": pw_error}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    user = User(name=name, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    login_user(user)
    return jsonify({"user": user.to_public_dict()}), 201


@auth_bp.post("/login")
@limiter.limit("10 per minute")
def login():
    data = request.get_json(silent=True) or {}
    email = clean_text(data.get("email", ""), max_len=255).lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401

    login_user(user, remember=True)
    return jsonify({"user": user.to_public_dict()}), 200


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logged out."}), 200


@auth_bp.get("/me")
def me():
    if not current_user.is_authenticated:
        return jsonify({"user": None}), 200
    return jsonify({"user": current_user.to_public_dict()}), 200


@auth_bp.post("/forgot-password")
@limiter.limit("5 per hour")
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = clean_text(data.get("email", ""), max_len=255).lower()

    # Always return the same generic message regardless of whether the account
    # exists, so this endpoint can't be used to enumerate registered emails.
    generic_message = {"message": "If that email is registered, a reset link has been sent."}

    if not is_valid_email(email):
        return jsonify(generic_message), 200

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify(generic_message), 200

    raw_token = secrets.token_urlsafe(32)
    reset_record = PasswordResetToken(
        user_id=user.id,
        token_hash=_hash_token(raw_token),
        expires_at=datetime.utcnow() + timedelta(minutes=RESET_TOKEN_TTL_MINUTES),
    )
    db.session.add(reset_record)
    db.session.commit()

    frontend_url = current_app.config.get("FRONTEND_URL", "http://localhost:5173")
    reset_link = f"{frontend_url}/reset-password?token={raw_token}"

    emailed = send_password_reset_email(current_app.config, user.email, reset_link)

    if emailed:
        return jsonify(generic_message), 200

    # No SMTP configured (e.g. local dev) - surface the link directly instead
    # of silently failing, the same fallback pattern used for watsonx.ai.
    return (
        jsonify(
            {
                "message": "Email isn't configured on this server, so here's your reset link directly (for local testing).",
                "dev_reset_link": reset_link,
            }
        ),
        200,
    )


@auth_bp.post("/reset-password")
@limiter.limit("10 per hour")
def reset_password():
    data = request.get_json(silent=True) or {}
    token = str(data.get("token", "")).strip()
    new_password = data.get("password", "")

    if not token:
        return jsonify({"error": "Invalid or missing reset token."}), 400

    valid_pw, pw_error = is_valid_password(new_password)
    if not valid_pw:
        return jsonify({"error": pw_error}), 400

    token_hash = _hash_token(token)
    record = PasswordResetToken.query.filter_by(token_hash=token_hash, used=False).first()

    if not record or record.expires_at < datetime.utcnow():
        return jsonify({"error": "This reset link is invalid or has expired. Request a new one."}), 400

    user = User.query.get(record.user_id)
    if not user:
        return jsonify({"error": "This reset link is invalid or has expired. Request a new one."}), 400

    user.set_password(new_password)
    record.used = True
    db.session.commit()
    return jsonify({"message": "Password updated. You can now log in."}), 200
