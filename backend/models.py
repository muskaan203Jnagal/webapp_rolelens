from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def to_public_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "email": self.email}


class Analysis(db.Model):
    """A saved decode+match result. Only ever created from a real analysis the
    user actually ran - nothing here is generated or fabricated for display."""

    __tablename__ = "analyses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    job_title = db.Column(db.String(200), nullable=False)
    normalized_role = db.Column(db.String(200), nullable=False)
    plain_explanation = db.Column(db.Text, nullable=False, default="")
    required_skills = db.Column(db.Text, nullable=False, default="[]")  # JSON-encoded list
    matched_skills = db.Column(db.Text, nullable=False, default="[]")
    missing_skills = db.Column(db.Text, nullable=False, default="[]")

    match_percentage = db.Column(db.Integer, nullable=False)
    recommendation = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.String(20), nullable=False)
    reason = db.Column(db.Text, nullable=False, default="")
    career_path = db.Column(db.Text, nullable=False, default="[]")  # JSON-encoded list
    learning_resources = db.Column(db.Text, nullable=False, default="[]")  # JSON-encoded list

    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_summary_dict(self) -> dict:
        return {
            "id": self.id,
            "job_title": self.job_title,
            "normalized_role": self.normalized_role,
            "match_percentage": self.match_percentage,
            "recommendation": self.recommendation,
            "confidence": self.confidence,
            "created_at": self.created_at.isoformat(),
        }

    def to_full_dict(self) -> dict:
        import json

        data = self.to_summary_dict()
        data.update(
            {
                "plain_explanation": self.plain_explanation,
                "required_skills": json.loads(self.required_skills or "[]"),
                "matched_skills": json.loads(self.matched_skills or "[]"),
                "missing_skills": json.loads(self.missing_skills or "[]"),
                "reason": self.reason,
                "career_path": json.loads(self.career_path or "[]"),
                "learning_resources": json.loads(self.learning_resources or "[]"),
            }
        )
        return data


class PasswordResetToken(db.Model):
    """A single-use, expiring token for resetting a forgotten password. We
    store a hash of the token (not the token itself) so a database leak alone
    can't be used to reset accounts."""

    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    token_hash = db.Column(db.String(64), unique=True, nullable=False, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
