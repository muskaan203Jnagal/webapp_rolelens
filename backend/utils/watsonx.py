"""
AI provider layer for RoleLens.

Tries IBM watsonx.ai first (the project's primary provider), falls back to
Google Gemini, and finally falls back to a deterministic rule-based mock -
so every function here always returns a usable result, regardless of
credentials, quota, or network conditions.
"""
import json
import re
import logging
import requests

from utils.skill_matching import score_match as _score_match

log = logging.getLogger("rolelens.ai")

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


def is_watsonx_configured(config) -> bool:
    return bool(config.get("WATSONX_API_KEY") and config.get("WATSONX_PROJECT_ID"))


def is_gemini_configured(config) -> bool:
    return bool(config.get("GEMINI_API_KEY"))


def is_configured(config) -> bool:
    return is_watsonx_configured(config) or is_gemini_configured(config)


def _call_watsonx(config, prompt: str, max_tokens: int = 400) -> str:
    token = _get_iam_token(config["WATSONX_API_KEY"])
    url = f"{config['WATSONX_URL']}/ml/v1/text/generation?version=2023-05-29"
    body = {
        "input": prompt,
        "parameters": {"decoding_method": "greedy", "max_new_tokens": max_tokens, "repetition_penalty": 1.1},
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
    return resp.json()["results"][0]["generated_text"]


def _call_gemini(config, prompt: str, max_tokens: int = 400, response_schema: dict = None,
                  temperature: float = 0.3) -> str:
    model = config.get("GEMINI_MODEL", "gemini-flash-latest")
    try:
        return _call_gemini_model(config, model, prompt, max_tokens, response_schema, temperature)
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404 and model != "gemini-flash-latest":
            log.warning("Gemini model %r not found for this key, retrying with gemini-flash-latest", model)
            return _call_gemini_model(config, "gemini-flash-latest", prompt, max_tokens, response_schema, temperature)
        raise


def _call_gemini_model(config, model: str, prompt: str, max_tokens: int,
                        response_schema: dict = None, temperature: float = 0.3,
                        _disable_thinking: bool = True) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    generation_config = {
        "maxOutputTokens": max_tokens,
        "temperature": temperature,
    }

    if response_schema is not None:
        generation_config["response_mime_type"] = "application/json"
        generation_config["response_schema"] = response_schema

    if _disable_thinking:
        # Gemini 2.5+ models "think" before answering, and those internal
        # reasoning tokens are billed against maxOutputTokens - on a short
        # budget this can silently consume the whole thing, leaving a
        # response with finishReason=MAX_TOKENS and no visible text at all
        # (a confirmed, widely-reported Gemini API behavior). Not every
        # model/version accepts this field though - some reject it outright
        # with a 400, which is handled below by retrying once without it.
        generation_config["thinkingConfig"] = {"thinkingBudget": 0}

    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": generation_config,
    }
    resp = requests.post(
        url,
        headers={"Content-Type": "application/json", "x-goog-api-key": config["GEMINI_API_KEY"]},
        json=body,
        timeout=20,
    )

    if resp.status_code == 400 and _disable_thinking:
        # This specific model/version doesn't accept thinkingConfig at all -
        # retry once without it rather than failing the whole request over a
        # parameter this model doesn't support.
        log.warning(
            "Gemini rejected thinkingConfig for model %r (likely unsupported on this version), "
            "retrying without it. Response: %s", model, resp.text[:300],
        )
        return _call_gemini_model(config, model, prompt, max_tokens, response_schema, temperature,
                                   _disable_thinking=False)

    resp.raise_for_status()
    data = resp.json()

    candidates = data.get("candidates") or []
    if not candidates:
        block_reason = data.get("promptFeedback", {}).get("blockReason", "no candidates returned")
        raise RuntimeError(f"Gemini returned no usable response ({block_reason})")

    candidate = candidates[0]
    parts = candidate.get("content", {}).get("parts")
    if not parts:
        raise RuntimeError(f"Gemini returned empty content (finishReason={candidate.get('finishReason')})")

    return parts[0].get("text", "")


def _call_ai(config, prompt: str, max_tokens: int = 400, response_schema: dict = None,
             temperature: float = 0.3) -> str:
    """temperature and response_schema only affect the Gemini path.
    watsonx.ai already uses decoding_method='greedy' in _call_watsonx(),
    which is deterministic by construction (the watsonx equivalent of
    temperature=0) - no change needed there for the consistency fix."""
    if is_watsonx_configured(config):
        try:
            return _call_watsonx(config, prompt, max_tokens)
        except Exception:
            if not is_gemini_configured(config):
                raise
    return _call_gemini(config, prompt, max_tokens, response_schema, temperature)


def _salvage(text: str, open_char: str, close_char: str):
    start = text.find(open_char)
    if start == -1:
        return None
    partial = text[start:]

    in_string, escape = False, False
    stack = []
    last_safe_comma = -1
    for i, ch in enumerate(partial):
        if escape:
            escape = False
            continue
        if ch == "\\" and in_string:
            escape = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch in "{[":
            stack.append(ch)
        elif ch in "}]":
            if stack:
                stack.pop()
        elif ch == "," and stack:
            last_safe_comma = i

    if last_safe_comma == -1:
        return None

    closing = "".join("]" if b == "[" else "}" for b in reversed(stack))
    candidate = partial[:last_safe_comma] + closing
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        return None


def _harvest_quoted_strings(text: str, min_len: int = 2, max_len: int = 80):
    """Last-resort recovery for array-shaped responses where the model
    dropped the brackets entirely - e.g. returned a bulleted list like
    '- "Patient Assessment"\\n- "Care Planning"' instead of a JSON array.
    Pulls every quoted substring out and treats each as one list item,
    regardless of what (if any) punctuation surrounds them. An unbalanced
    quote count (a missing opening or closing quote somewhere in the
    response) can shift the pairing and produce junk fragments like a bare
    comma - those are filtered out by requiring real letters in the result.

    Kept as a defense-in-depth fallback for the watsonx.ai path, which has
    no structured-output equivalent to Gemini's response_schema. On the
    Gemini path this function should now rarely if ever be needed, since
    response_schema constrains the model's output directly."""
    items = re.findall(r'"([^"\n]{%d,%d})"' % (min_len, max_len), text)
    seen = set()
    result = []
    for item in items:
        item = item.strip(" ,;:-\u2022").strip()
        key = item.lower()
        if item and key not in seen and re.search(r"[A-Za-z]{2,}", item):
            seen.add(key)
            result.append(item)
    return result


# ---------------------------------------------------------------------------
# Structured-output schemas (Gemini path only - see _call_gemini_model).
# Each shape mirrors exactly what the corresponding prompt asks for, so the
# API itself rejects any response that doesn't match rather than relying on
# the model choosing to follow the text instructions.
# ---------------------------------------------------------------------------
_SKILLS_ARRAY_SCHEMA = {
    "type": "array",
    "items": {"type": "string"},
}

_DECODE_JOB_SCHEMA = {
    "type": "object",
    "properties": {
        "normalized_role": {"type": "string"},
        "required_skills": {"type": "array", "items": {"type": "string"}},
        "plain_explanation": {"type": "string"},
    },
    "required": ["normalized_role", "required_skills", "plain_explanation"],
}

_ROLE_SUGGESTIONS_SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "role": {"type": "string"},
            "required_skills": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["role", "required_skills"],
    },
}

# Shared instruction injected into every prompt that produces a skill list
# (resume extraction AND job decoding). This is the direct fix for the
# compound-skill bug: before this, the two prompts had no shared rule about
# granularity, so the same underlying skill could come back as one combined
# phrase from one call and as separate atomic items from the other, which
# broke exact/alias matching between them (see skill_matching.py's
# compound-phrase fix, which remains in place as a second line of defense).
_SKILL_GRANULARITY_RULE = (
    "Always list each skill as one atomic, standalone item. If the source text "
    "groups two distinct skills together (for example 'Patient Assessment & Care "
    "Planning'), split them into two separate array items. Never combine two "
    "distinct skills into one string using '&', '/', or 'and'. "
)


def _extract_json(text: str):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    return _salvage(text, "{", "}")


def _extract_json_array(text: str):
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    salvaged = _salvage(text, "[", "]")
    if salvaged is not None:
        return salvaged
    harvested = _harvest_quoted_strings(text)
    return harvested if harvested else None


def _looks_like_valid_reason(text: str, missing_skills: list) -> bool:
    if not text or len(text) < 12 or " " not in text.strip():
        return False
    stripped = text.lower().strip(" .!\"'")
    missing_joined = ", ".join(s.lower() for s in missing_skills).strip()
    if missing_joined and stripped == missing_joined:
        return False
    return True


def extract_skills_from_text(config, resume_text: str) -> list:
    if is_configured(config):
        try:
            prompt = (
                "Extract a flat JSON array of professional skills (tools, languages, "
                "frameworks, soft skills) mentioned in this resume text. "
                + _SKILL_GRANULARITY_RULE +
                "Where a skill matches one of these common industry terms, use the exact "
                "wording from this list rather than inventing your own phrasing: "
                f"{', '.join(_COMMON_SKILLS_TITLED)}. "
                "For skills not on this list, use standard, widely-recognized industry "
                "terminology. "
                "Respond with ONLY a single-line, compact JSON array of strings, starting with "
                "[ and ending with ] - for example [\"Python\",\"SQL\",\"Communication\"]. "
                "Do not use bullet points, dashes, or numbered lists. No markdown, no line "
                "breaks, no explanation, nothing before or after the array.\n\nResume:\n"
                f"{resume_text[:4000]}"
            )
            # temperature=0: this is a factual extraction task, not a creative
            # one - we want the most consistent, repeatable reading of the
            # resume, not stylistic variation between calls.
            raw = _call_ai(config, prompt, max_tokens=600,
                            response_schema=_SKILLS_ARRAY_SCHEMA, temperature=0)
            skills = _extract_json_array(raw)
            if isinstance(skills, list):
                return [str(s).strip() for s in skills if str(s).strip()][:40]
            log.warning("AI skill extraction returned an unparseable response, falling back to mock. Raw: %r", raw[:300])
        except Exception as e:
            log.warning("AI skill extraction failed (%s), falling back to mock", e)

    return _mock_extract_skills(resume_text)


def decode_job_title(config, job_title: str, job_description: str) -> dict:
    if is_configured(config):
        try:
            prompt = (
                "You decode confusing or inflated job titles for job seekers. "
                "Given a job title and description, respond with ONLY this compact, single-line "
                'JSON shape (no markdown, no line breaks): {"normalized_role": "...", '
                '"required_skills": ["...", "..."], "plain_explanation": "one or two sentences max"} '
                + _SKILL_GRANULARITY_RULE +
                f"\n\nJob title: {job_title}\nJob description: {job_description[:3000]}"
            )
            # temperature=0: the required-skills list should be the same,
            # reproducible reading of the description every time - it feeds
            # directly into match scoring, so it needs to be as deterministic
            # as the score itself, not creatively varied between calls.
            raw = _call_ai(config, prompt, max_tokens=900,
                            response_schema=_DECODE_JOB_SCHEMA, temperature=0)
            parsed = _extract_json(raw)
            if parsed and "normalized_role" in parsed:
                parsed.setdefault("plain_explanation", "")
                parsed["required_skills"] = [str(s) for s in parsed.get("required_skills", [])][:20]
                return parsed
            log.warning("AI job decode returned an unparseable response, falling back to mock. Raw: %r", raw[:300])
        except Exception as e:
            log.warning("AI job decode failed (%s), falling back to mock", e)

    return _mock_decode_job_title(job_title, job_description)


def analyze_match(config, user_skills: list, normalized_role: str, required_skills: list) -> dict:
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
            # temperature stays at the default (0.3) here deliberately - this
            # is the one AI call in the app that produces user-facing prose
            # rather than structured data the app logic depends on, so a
            # little natural variation between calls is fine and even
            # desirable. The match_percentage itself is never touched here -
            # it's already fully deterministic from _score_match() above.
            raw = _call_ai(config, prompt, max_tokens=120).strip()
            candidate = raw.split("\n")[0].strip().strip('"')
            if _looks_like_valid_reason(candidate, missing):
                reason = candidate
            else:
                log.warning("AI reason failed validation, using rule-based reason. Raw: %r", raw[:200])
        except Exception as e:
            log.warning("AI reason generation failed (%s), using rule-based reason", e)

    return {
        "match_percentage": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "recommendation": recommendation,
        "confidence": confidence,
        "reason": reason,
    }


def suggest_roles_for_skills(config, user_skills: list) -> list:
    if is_configured(config):
        try:
            prompt = (
                "A person has these skills: " + ", ".join(user_skills[:25]) + ". "
                "Suggest 5 real-world job roles (from ANY industry - not just tech - "
                "e.g. could be marketing, healthcare, finance, education, sales, design, etc., "
                "whichever genuinely fit) that this skillset suits well. "
                + _SKILL_GRANULARITY_RULE +
                "Respond with ONLY a compact, single-line JSON array, no markdown, no line breaks, "
                'no preamble, in this exact shape: [{"role": "...", "required_skills": ["...", "..."]}, ...]'
            )
            # temperature=0.2 (not 0): unlike extraction/decoding, this task
            # asks the model to genuinely generate candidate roles rather than
            # read facts off a fixed source text, so a small amount of
            # variation is acceptable - but it's kept low, not the default
            # 0.3, since the required_skills it invents still feed directly
            # into deterministic scoring below and shouldn't swing wildly
            # between calls for the same skill set.
            raw = _call_ai(config, prompt, max_tokens=700,
                            response_schema=_ROLE_SUGGESTIONS_SCHEMA, temperature=0.2)
            roles = _extract_json_array(raw)
            if isinstance(roles, list):
                scored = []
                for entry in roles[:5]:
                    if not isinstance(entry, dict):
                        log.warning("Skipping malformed role suggestion entry: %r", entry)
                        continue
                    role_name = str(entry.get("role", "")).strip()
                    required = [str(s).strip() for s in entry.get("required_skills", []) if str(s).strip()]
                    if not role_name or not required:
                        continue
                    score, matched, _ = _score_match(user_skills, required)
                    scored.append({"role": role_name, "match_percentage": score, "matched_skills": matched})
                if scored:
                    scored.sort(key=lambda r: r["match_percentage"], reverse=True)
                    return scored[:5]
                log.warning("AI role suggestions had no usable entries, falling back to static catalog")
        except Exception as e:
            log.warning("AI role suggestion failed (%s), falling back to static catalog", e)

    return _mock_suggest_roles(user_skills)


from utils.skill_catalog import COMMON_SKILLS as _COMMON_SKILLS_TITLED

_COMMON_SKILLS = [s.lower() for s in _COMMON_SKILLS_TITLED]


def _mock_extract_skills(resume_text: str) -> list:
    text_lower = resume_text.lower()
    found = [skill for skill in _COMMON_SKILLS if skill in text_lower]
    return [s.title() for s in found][:25]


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

    return {"normalized_role": normalized_role, "plain_explanation": explanation, "required_skills": required_skills}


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


def _mock_suggest_roles(user_skills: list) -> list:
    scored = []
    for role in _ROLE_CATALOG:
        score, matched, _ = _score_match(user_skills, role["skills"])
        if score > 0:
            pretty_matched = [s.upper() if s.lower() in ("sql", "aws", "gcp") else s.title() for s in matched]
            scored.append({"role": role["name"], "match_percentage": score, "matched_skills": pretty_matched})
    scored.sort(key=lambda r: r["match_percentage"], reverse=True)
    return scored[:5]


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