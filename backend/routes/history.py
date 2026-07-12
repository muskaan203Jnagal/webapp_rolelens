import io
import json

from flask import Blueprint, request, jsonify, send_file
from flask_login import login_required, current_user

from extensions import db, limiter
from models import Analysis
from utils.security import clean_text, clean_skill_list
from utils.pdf_export import build_pdf

history_bp = Blueprint("history", __name__, url_prefix="/api/history")

# Sane cap so one account can't grow the table unbounded; oldest record is
# dropped once a user hits this so the feature stays maintenance-free.
MAX_HISTORY_PER_USER = 200


@history_bp.post("")
@login_required
@limiter.limit("60 per hour")
def save_analysis():
    """Persist a decode+match result the user just ran. Called automatically
    by the frontend right after a successful match - never user-fabricated."""
    data = request.get_json(silent=True) or {}
    job_title = clean_text(data.get("job_title", ""), max_len=200)
    decoded = data.get("decoded") or {}
    match = data.get("match") or {}

    normalized_role = clean_text(decoded.get("normalized_role", ""), max_len=200)
    plain_explanation = clean_text(decoded.get("plain_explanation", ""), max_len=2000)
    required_skills = clean_skill_list(decoded.get("required_skills", []))

    match_percentage = match.get("match_percentage")
    recommendation = clean_text(str(match.get("recommendation", "")), max_len=50)
    confidence = clean_text(str(match.get("confidence", "")), max_len=20)
    reason = clean_text(str(match.get("reason", "")), max_len=500)
    matched_skills = clean_skill_list(match.get("matched_skills", []))
    missing_skills = clean_skill_list(match.get("missing_skills", []))

    if not job_title or not normalized_role or not isinstance(match_percentage, int):
        return jsonify({"error": "Incomplete analysis data."}), 400

    existing_count = Analysis.query.filter_by(user_id=current_user.id).count()
    if existing_count >= MAX_HISTORY_PER_USER:
        oldest = (
            Analysis.query.filter_by(user_id=current_user.id).order_by(Analysis.created_at.asc()).first()
        )
        if oldest:
            db.session.delete(oldest)

    record = Analysis(
        user_id=current_user.id,
        job_title=job_title,
        normalized_role=normalized_role,
        plain_explanation=plain_explanation,
        required_skills=json.dumps(required_skills),
        matched_skills=json.dumps(matched_skills),
        missing_skills=json.dumps(missing_skills),
        match_percentage=match_percentage,
        recommendation=recommendation,
        confidence=confidence,
        reason=reason,
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({"id": record.id}), 201


@history_bp.get("")
@login_required
def list_history():
    records = (
        Analysis.query.filter_by(user_id=current_user.id)
        .order_by(Analysis.created_at.desc())
        .limit(MAX_HISTORY_PER_USER)
        .all()
    )
    return jsonify({"history": [r.to_summary_dict() for r in records]}), 200


@history_bp.get("/<int:analysis_id>")
@login_required
def get_analysis(analysis_id):
    record = Analysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
    if not record:
        return jsonify({"error": "That analysis was not found."}), 404
    return jsonify(record.to_full_dict()), 200


@history_bp.delete("/<int:analysis_id>")
@login_required
def delete_analysis(analysis_id):
    record = Analysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
    if not record:
        return jsonify({"error": "That analysis was not found."}), 404
    db.session.delete(record)
    db.session.commit()
    return jsonify({"message": "Deleted."}), 200


@history_bp.get("/<int:analysis_id>/pdf")
@login_required
@limiter.limit("30 per hour")
def download_pdf(analysis_id):
    record = Analysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
    if not record:
        return jsonify({"error": "That analysis was not found."}), 404

    try:
        pdf_bytes = build_pdf(record)
    except Exception:
        return jsonify({"error": "Could not generate the PDF. Please try again."}), 500

    filename = f"rolelens-{record.normalized_role.lower().replace(' ', '-')[:40]}-{record.id}.pdf"
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )
