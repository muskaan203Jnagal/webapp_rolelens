import re
import bleach

# Extremely small allow-list: none of our text inputs (job titles, descriptions,
# skill names) should ever contain markup. Anything else is stripped.
_ALLOWED_TAGS = []
_ALLOWED_ATTRS = {}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def clean_text(value: str, max_len: int = 5000) -> str:
    """Strip HTML/script content and enforce a length ceiling on any free-text field."""
    if not isinstance(value, str):
        return ""
    value = value.strip()[:max_len]
    # bleach.clean strips tags/attributes not on the allow-list and escapes the rest,
    # which neutralizes <script>, onerror=, javascript:, etc.
    return bleach.clean(value, tags=_ALLOWED_TAGS, attributes=_ALLOWED_ATTRS, strip=True)


def clean_skill_list(skills) -> list:
    """Normalize a list of skill tags: dedupe (case-insensitive), sanitize, cap length/count."""
    if not isinstance(skills, list):
        return []
    seen = set()
    cleaned = []
    for raw in skills[:100]:  # hard cap so one request can't flood the payload
        text = clean_text(str(raw), max_len=60)
        if not text:
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(text)
    return cleaned


def is_valid_email(value: str) -> bool:
    return bool(value) and len(value) <= 255 and bool(EMAIL_RE.match(value))


def is_valid_password(value: str) -> tuple[bool, str]:
    if not value or len(value) < 8:
        return False, "Password must be at least 8 characters."
    if len(value) > 128:
        return False, "Password is too long."
    return True, ""


def allowed_resume_extension(filename: str, allowed: set) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed
