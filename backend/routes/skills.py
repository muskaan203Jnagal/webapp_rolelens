from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required

from extensions import limiter
from utils.security import clean_skill_list, allowed_resume_extension
from utils.resume_parser import extract_text
from utils.watsonx import extract_skills_from_text
from utils.skill_catalog import COMMON_SKILLS

skills_bp = Blueprint("skills", __name__, url_prefix="/api/skills")


@skills_bp.get("/catalog")
def skill_catalog():
    """Static reference list used for client-side autocomplete - no user data,
    safe to serve without auth."""
    return jsonify({"skills": COMMON_SKILLS}), 200


@skills_bp.post("/from-resume")
@login_required
@limiter.limit("15 per hour")
def skills_from_resume():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file was uploaded."}), 400

    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    config = current_app.config
    if not allowed_resume_extension(file.filename, config["ALLOWED_RESUME_EXTENSIONS"]):
        return jsonify({"error": "Only PDF, DOCX, or TXT files are supported."}), 400

    extension = file.filename.rsplit(".", 1)[1].lower()

    # File is read fully into memory for parsing and is never written to disk.
    # MAX_CONTENT_LENGTH on the Flask app already rejects oversized bodies before
    # we get here; this is a defense-in-depth check on the stream itself.
    try:
        text = extract_text(file, extension)
    except Exception:
        return jsonify({"error": "Could not read that file. Please try a different resume."}), 422
    finally:
        file.close()  # drop the in-memory buffer as soon as we're done

    if not text.strip():
        return jsonify({"error": "We couldn't extract any text from that resume. Try a different format."}), 422

    skills = extract_skills_from_text(current_app.config, text)
    return jsonify({"skills": skills}), 200


@skills_bp.post("/merge")
@login_required
def merge_skills():
    """Merge manually-entered skills with resume-extracted skills, deduped."""
    data = request.get_json(silent=True) or {}
    manual = clean_skill_list(data.get("manual_skills", []))
    from_resume = clean_skill_list(data.get("resume_skills", []))

    seen = set()
    merged = []
    for skill in manual + from_resume:
        key = skill.lower()
        if key not in seen:
            seen.add(key)
            merged.append(skill)

    return jsonify({"skills": merged}), 200
