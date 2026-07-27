from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required

from extensions import limiter
from utils.security import clean_text, clean_skill_list
from utils.watsonx import decode_job_title, analyze_match, suggest_roles_for_skills
from utils.career_data import get_career_path, get_learning_resources

analyze_bp = Blueprint("analyze", __name__, url_prefix="/api/analyze")


@analyze_bp.post("/decode-job")
@login_required
@limiter.limit("20 per hour")
def decode_job():
    data = request.get_json(silent=True) or {}
    job_title = clean_text(data.get("job_title", ""), max_len=200)
    job_description = clean_text(data.get("job_description", ""), max_len=6000)

    if not job_title:
        return jsonify({"error": "Job title is required."}), 400
    if not job_description:
        return jsonify({"error": "Job description is required."}), 400

    result = decode_job_title(current_app.config, job_title, job_description)
    return jsonify(result), 200


@analyze_bp.post("/match")
@login_required
@limiter.limit("20 per hour")
def match():
    data = request.get_json(silent=True) or {}
    user_skills = clean_skill_list(data.get("user_skills", []))
    normalized_role = clean_text(data.get("normalized_role", ""), max_len=200)
    required_skills = clean_skill_list(data.get("required_skills", []))

    if not user_skills:
        return jsonify({"error": "Add at least one skill before running a match."}), 400
    if not required_skills:
        return jsonify({"error": "No required skills to match against. Decode a job first."}), 400

    result = analyze_match(current_app.config, user_skills, normalized_role, required_skills)

    # Static, curated additions - not generated per-request, so nothing here
    # can be an AI-fabricated fact.
    result["career_path"] = get_career_path(normalized_role)
    result["learning_resources"] = get_learning_resources(result.get("missing_skills", []))

    return jsonify(result), 200


@analyze_bp.post("/suggest-roles")
@login_required
@limiter.limit("20 per hour")
def suggest_roles():
    data = request.get_json(silent=True) or {}
    user_skills = clean_skill_list(data.get("user_skills", []))

    if not user_skills:
        return jsonify({"error": "Add at least one skill to get role suggestions."}), 400

    suggestions = suggest_roles_for_skills(current_app.config, user_skills)
    return jsonify({"suggestions": suggestions}), 200
