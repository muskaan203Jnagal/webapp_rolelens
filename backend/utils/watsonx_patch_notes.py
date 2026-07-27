"""
REFERENCE FILE - not imported directly.

This contains the corrected versions of functions that already exist in
watsonx.py. Copy each function below over its same-named counterpart in
watsonx.py, and add the two new helper functions
(_looks_like_valid_reason, _extract_json) alongside the existing ones.

WHAT CHANGED AND WHY
---------------------------------------------------------------------------
1. analyze_match() no longer accepts an AI-generated "reason" blindly.
   Bug seen in production: for one request, the AI's one-line explanation
   came back as literally "PHP, XAMP" - not a sentence, just an echo of
   input tokens. The code had no check that the response actually looked
   like an explanation before using it. _looks_like_valid_reason() rejects
   responses that are too short, contain no spaces (i.e. aren't a real
   sentence), or are suspiciously close to just the missing-skills list
   restated - falling back to the reliable rule-based sentence instead.

2. _extract_json() (used by decode_job_title) previously died completely
   if the model's JSON object got truncated before the closing brace -
   same root cause as the skill-extraction truncation bug fixed earlier,
   just never patched here too. It now salvages a partial object the same
   way _extract_json_array() already does for lists.

3. _score_match() is replaced by utils.skill_matching.score_match(), which
   is alias-aware (e.g. "Git" now satisfies a "Version Control"
   requirement). Import it at the top of watsonx.py:

       from utils.skill_matching import score_match as _score_match

   and delete the old _score_match() function body - the import above
   gives it the same name so every existing call site keeps working
   unchanged.
---------------------------------------------------------------------------
"""

import re
import json


def _looks_like_valid_reason(text: str, missing_skills: list) -> bool:
    """Rejects AI output that isn't actually a sentence - guards against the
    exact failure seen in production, where the model echoed back raw input
    tokens (e.g. "PHP, XAMP") instead of an explanation."""
    if not text or len(text) < 12:
        return False
    if " " not in text.strip():
        return False  # a single token is never a valid one-sentence explanation
    # If the entire response is just the missing-skills list restated with no
    # other words, it's not an explanation - it's an echo.
    stripped = text.lower().strip(" .!\"'")
    missing_joined = ", ".join(s.lower() for s in missing_skills).strip()
    if missing_joined and stripped == missing_joined:
        return False
    return True


def _extract_json(text: str):
    """Parses a JSON object out of raw model output, salvaging a partial
    result if the response was truncated before the closing brace - mirrors
    _extract_json_array()'s salvage behavior for the object case. Tracks
    open brackets/braces so it can correctly close a response truncated
    mid-array (e.g. inside "required_skills": [...]), not just truncated
    at the object's top level."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass  # fall through to salvage below

    start = text.find("{")
    if start == -1:
        return None
    partial = text[start:]

    # Trim back to the last comma that sits outside any string literal, then
    # close every bracket/brace that's still open at that point, innermost
    # first, so a truncation inside a nested array still yields valid JSON.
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


# ---------------------------------------------------------------------------
# analyze_match(): only the reason-acceptance line changes. Everything above
# and below this excerpt in the real function stays exactly as it is today.
# ---------------------------------------------------------------------------
def _analyze_match_reason_excerpt():
    """
    Inside analyze_match(), find this block:

        raw = _call_ai(config, prompt, max_tokens=80).strip()
        if raw:
            reason = raw.split("\\n")[0].strip().strip('"')

    Replace it with:

        raw = _call_ai(config, prompt, max_tokens=80).strip()
        candidate = raw.split("\\n")[0].strip().strip('"')
        if _looks_like_valid_reason(candidate, missing):
            reason = candidate
        else:
            log.warning("AI reason failed validation, using rule-based reason. Raw: %r", raw[:200])
    """
