"""
Thin wrapper around IBM watsonx.ai's text generation endpoint.

If WATSONX_API_KEY / WATSONX_PROJECT_ID are not configured (or the live call
fails for any reason), every function below falls back to a rule-based mock
so the app keeps working end-to-end without credentials.
"""
import json
import re
import requests

_IAM_TOKEN_URL = "https://iam.cloud.ibm.com/identity/token"

_token_cache = {"token": None, "exp": 0}


def _get_iam_token(api_key: str) -> str:
    import time

    if _token_cache["token"] and _token_cache["exp"] > time.time() + 30:
        return _token_cache["token"]

    resp = requests.post(
        _IAM_TOKEN_URL,
        data={"grant_type": "urn:ibm:params:oauth:grant-type:apikey", "apikey": api_key},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    _token_cache["token"] = data["access_token"]
    _token_cache["exp"] = time.time() + data.get("expires_in", 3600)
    return _token_cache["token"]


def is_configured(config) -> bool:
    """config is Flask's app.config (dict-like)."""
    return bool(config.get("WATSONX_API_KEY") and config.get("WATSONX_PROJECT_ID"))


def _call_watsonx(config, prompt: str, max_tokens: int = 400) -> str:
    token = _get_iam_token(config["WATSONX_API_KEY"])
    url = f"{config['WATSONX_URL']}/ml/v1/text/generation?version=2023-05-29"
    body = {
        "input": prompt,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens": max_tokens,
            "repetition_penalty": 1.1,
        },
        "model_id": config["WATSONX_MODEL_ID"],
        "project_id": config["WATSONX_PROJECT_ID"],
    }
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=body,
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["results"][0]["generated_text"]


def _extract_json(text: str) -> dict | None:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


# ---------------------------------------------------------------------------
# Public functions - each tries watsonx first, then falls back to a mock.
# ---------------------------------------------------------------------------

def extract_skills_from_text(config, resume_text: str) -> list:
    if is_configured(config):
        try:
            prompt = (
                "Extract a flat JSON array of professional skills (tools, languages, "
                "frameworks, soft skills) mentioned in this resume text. "
                "Respond with ONLY a JSON array of strings, nothing else.\n\nResume:\n"
                f"{resume_text[:4000]}"
            )
            raw = _call_watsonx(config, prompt, max_tokens=300)
            match = re.search(r"\[.*\]", raw, re.DOTALL)
            if match:
                skills = json.loads(match.group(0))
                if isinstance(skills, list):
                    return [str(s).strip() for s in skills if str(s).strip()][:40]
        except Exception:
            pass  # fall through to mock

    return _mock_extract_skills(resume_text)


def decode_job_title(config, job_title: str, job_description: str) -> dict:
    if is_configured(config):
        try:
            prompt = (
                "You decode confusing or inflated job titles for job seekers. "
                "Given a job title and description, respond with ONLY this JSON shape:\n"
                '{"normalized_role": "...", "plain_explanation": "...", "required_skills": ["..."]}\n\n'
                f"Job title: {job_title}\nJob description: {job_description[:3000]}"
            )
            raw = _call_watsonx(config, prompt, max_tokens=400)
            parsed = _extract_json(raw)
            if parsed and "normalized_role" in parsed:
                parsed["required_skills"] = [str(s) for s in parsed.get("required_skills", [])][:20]
                return parsed
        except Exception:
            pass

    return _mock_decode_job_title(job_title, job_description)


def analyze_match(config, user_skills: list, normalized_role: str, required_skills: list) -> dict:
    # Match scoring is deterministic (not left to the LLM) so results are stable,
    # explainable, and reproducible - the AI is used for language, not the number.
    score, matched, missing = _score_match(user_skills, required_skills)
    recommendation, confidence, reason = _rule_based_verdict(score, matched, missing, required_skills)

    if is_configured(config):
        try:
            prompt = (
                "In one short sentence (max 25 words), explain to a job seeker why they "
                f"got a {score}% skill match for the role '{normalized_role}'. "
                f"They have: {', '.join(user_skills[:15]) or 'no listed skills'}. "
                f"Missing: {', '.join(missing[:10]) or 'nothing significant'}. "
                "Respond with ONLY the sentence, no preamble."
            )
            raw = _call_watsonx(config, prompt, max_tokens=80).strip()
            if raw:
                reason = raw.split("\n")[0].strip().strip('"')
        except Exception:
            pass

    return {
        "match_percentage": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "recommendation": recommendation,
        "confidence": confidence,
        "reason": reason,
    }


def suggest_roles_for_skills(config, user_skills: list) -> list:
    catalog = _ROLE_CATALOG
    scored = []
    for role in catalog:
        score, matched, _ = _score_match(user_skills, role["skills"])
        if score > 0:
            pretty_matched = [s.upper() if s.lower() in ("sql", "aws", "gcp") else s.title() for s in matched]
            scored.append({"role": role["name"], "match_percentage": score, "matched_skills": pretty_matched})
    scored.sort(key=lambda r: r["match_percentage"], reverse=True)
    return scored[:5]


# ---------------------------------------------------------------------------
# Mock / rule-based implementations (no external calls)
# ---------------------------------------------------------------------------

_COMMON_SKILLS = [
    "python", "java", "javascript", "typescript", "react", "node.js", "flask", "django",
    "sql", "mysql", "postgresql", "mongodb", "aws", "azure", "gcp", "docker", "kubernetes",
    "git", "html", "css", "machine learning", "deep learning", "tensorflow", "pytorch",
    "pandas", "numpy", "excel", "power bi", "tableau", "communication", "leadership",
    "project management", "agile", "scrum", "rest api", "graphql", "firebase", "figma",
    "c++", "c#", "go", "rust", "linux", "data analysis", "data structures", "algorithms",
]


def _mock_extract_skills(resume_text: str) -> list:
    text_lower = resume_text.lower()
    found = [skill for skill in _COMMON_SKILLS if skill in text_lower]
    return [s.title() if s.islower() and " " not in s else s.title() for s in found][:25]


_TITLE_KEYWORDS = {
    "growth": ("Marketing / Growth Specialist", ["seo", "analytics", "content strategy", "a/b testing"]),
    "ninja": ("Specialist / Individual Contributor", ["core domain expertise", "problem solving"]),
    "rockstar": ("Senior Individual Contributor", ["core domain expertise", "autonomy"]),
    "alchemist": ("Data / Analytics Specialist", ["data analysis", "sql", "storytelling with data"]),
    "wizard": ("Technical Specialist", ["core domain expertise", "debugging", "automation"]),
    "guru": ("Senior Specialist / Consultant", ["deep domain expertise", "mentoring"]),
    "engineer": ("Software Engineer", ["programming", "data structures", "system design", "git"]),
    "developer": ("Software Developer", ["programming", "debugging", "version control"]),
    "designer": ("Product / UI-UX Designer", ["figma", "wireframing", "user research"]),
    "analyst": ("Business / Data Analyst", ["excel", "sql", "data visualization"]),
    "manager": ("Team / Project Manager", ["planning", "stakeholder communication", "agile"]),
    "scientist": ("Data Scientist", ["python", "statistics", "machine learning", "sql"]),
    "architect": ("Solutions / Software Architect", ["system design", "cloud", "scalability"]),
}


def _mock_decode_job_title(job_title: str, job_description: str) -> dict:
    title_lower = job_title.lower()
    normalized_role, base_skills = "General / Unclear Role", ["communication", "problem solving"]
    for keyword, (role, skills) in _TITLE_KEYWORDS.items():
        if keyword in title_lower:
            normalized_role, base_skills = role, skills
            break

    desc_lower = job_description.lower()
    extra_skills = [s.title() for s in _COMMON_SKILLS if s in desc_lower]
    required_skills = list(dict.fromkeys([s.title() if s.islower() else s for s in base_skills] + extra_skills))[:15]

    explanation = (
        f"Behind the fancy title \"{job_title.strip()}\", this role most closely maps to a "
        f"{normalized_role}. Job titles like this are often used to sound trendy, but the day-to-day "
        f"work usually centers on the skills listed below."
    )

    return {
        "normalized_role": normalized_role,
        "plain_explanation": explanation,
        "required_skills": required_skills,
    }


def _score_match(user_skills: list, required_skills: list):
    if not required_skills:
        return 0, [], []
    user_set_lower = {s.lower() for s in user_skills}
    matched, missing = [], []
    for skill in required_skills:
        if skill.lower() in user_set_lower:
            matched.append(skill)
        else:
            missing.append(skill)
    score = round((len(matched) / len(required_skills)) * 100) if required_skills else 0
    return score, matched, missing


def _rule_based_verdict(score, matched, missing, required_skills):
    if score >= 70:
        recommendation, confidence = "Apply", "High" if score >= 85 else "Medium"
        reason = f"You already cover {len(matched)} of {len(required_skills)} key skills for this role - a strong overlap worth applying for."
    elif score >= 40:
        recommendation, confidence = "Apply with caution", "Medium"
        reason = f"You match {len(matched)} of {len(required_skills)} required skills; consider upskilling in {', '.join(missing[:2]) or 'the gaps'} before applying."
    else:
        recommendation, confidence = "Skip for now", "High" if score <= 15 else "Medium"
        reason = f"Only {len(matched)} of {len(required_skills)} required skills match - focus on {', '.join(missing[:2]) or 'core skills'} first."
    return recommendation, confidence, reason


_ROLE_CATALOG = [
    {"name": "Software Engineer", "skills": ["python", "java", "javascript", "git", "data structures", "algorithms", "sql"]},
    {"name": "Data Scientist", "skills": ["python", "machine learning", "pandas", "numpy", "sql", "statistics"]},
    {"name": "Frontend Developer", "skills": ["javascript", "react", "html", "css", "typescript"]},
    {"name": "Backend Developer", "skills": ["python", "flask", "django", "node.js", "sql", "rest api"]},
    {"name": "Data Analyst", "skills": ["excel", "sql", "power bi", "tableau", "data analysis"]},
    {"name": "DevOps Engineer", "skills": ["docker", "kubernetes", "aws", "linux", "git"]},
    {"name": "Mobile App Developer", "skills": ["flutter", "firebase", "javascript", "java"]},
    {"name": "Product Designer", "skills": ["figma", "communication", "html", "css"]},
]
