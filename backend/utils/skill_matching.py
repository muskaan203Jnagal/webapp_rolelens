"""
Skill aliasing for match scoring.

Plain exact-string matching means a user who lists "Git" gets zero credit
against a requirement of "Version Control" - same underlying skill, different
words. This table lets _score_match() (in watsonx.py) treat known synonyms
and abbreviations as equivalent, without making the comparison "fuzzy" in an
unpredictable way - it's still a fixed, deterministic lookup, not a
similarity score.

Each key maps to a set of strings that should all be treated as satisfying
one another. Add to this table over time as more mismatches like the
Git / Version Control case turn up - it's intentionally a living list, not
an attempt at a complete taxonomy.

COMPOUND-PHRASE BUG FIX (found in production testing)
---------------------------------------------------------------------------
Two AI calls can describe the exact same underlying skills with different
granularity: decode_job_title() might return a required skill as one
combined phrase ("Patient Assessment & Care Planning"), while
extract_skills_from_text() - parsing a resume mentioning the same phrase -
often returns it already split into separate atomic skills
("Patient Assessment", "Care Planning"). Plain exact/alias matching treats
these as two unrelated, unmatched skills, which tanked a real test case from
an expected near-100% match down to 17%.

_normalize_phrase() below splits any phrase on common connectors ("&", "/",
",", "and") into a set of lowercase atomic tokens, so a compound requirement
and its already-split components resolve to overlapping sets. This is a
second, independent check - not a replacement for the alias table above -
and only kicks in when neither exact match nor the alias table already found
a hit, so a genuine mismatch still scores as a mismatch.
"""

import re

# Splits on &, /, commas, and the word "and" (case-insensitive), each
# optionally surrounded by whitespace - e.g. "A & B", "A/B", "A, B", "A and B".
_CONNECTOR_RE = re.compile(r"\s*(?:&|/|,|\band\b)\s*", flags=re.IGNORECASE)


def _normalize_phrase(skill: str) -> set:
    """Splits a compound skill phrase into a set of lowercase atomic tokens.
    'Patient Assessment & Care Planning' -> {'patient assessment', 'care planning'}
    'Patient Assessment'                 -> {'patient assessment'}
    """
    parts = _CONNECTOR_RE.split(skill.strip())
    return {p.strip().lower() for p in parts if p.strip()}


def _phrases_overlap(a: str, b: str) -> bool:
    """True if a and b share at least one atomic sub-skill once both are
    split on connectors - handles compound-vs-atomic in either direction,
    and compound-vs-compound with partial overlap."""
    set_a, set_b = _normalize_phrase(a), _normalize_phrase(b)
    return bool(set_a & set_b)

_ALIAS_GROUPS = [
    {"version control", "git", "github", "gitlab"},
    {"javascript", "js"},
    {"typescript", "ts"},
    {"python", "py"},
    {"machine learning", "ml"},
    {"artificial intelligence", "ai"},
    {"kubernetes", "k8s"},
    {"postgresql", "postgres"},
    {"sql", "database", "databases", "rdbms", "relational databases"},
    {"debugging", "troubleshooting", "bug fixing"},
    {"programming", "coding", "software development", "development"},
    {"communication", "communication skills", "verbal communication"},
    {"project management", "pm"},
    {"user interface", "ui"},
    {"user experience", "ux"},
    {"continuous integration", "ci", "ci/cd", "continuous deployment", "cd"},
    {"rest api", "rest apis", "restful api", "api development", "apis"},
    {"data structures", "dsa", "data structures and algorithms"},
    {"algorithms", "dsa", "data structures and algorithms"},
    {"amazon web services", "aws"},
    {"google cloud platform", "gcp", "google cloud"},
    {"microsoft azure", "azure"},
    {"excel", "microsoft excel", "ms excel"},
    {"power bi", "powerbi"},
]

# Flatten into a lookup: skill (lowercase) -> the group it belongs to (frozenset)
_ALIAS_LOOKUP = {}
for group in _ALIAS_GROUPS:
    frozen = frozenset(group)
    for term in group:
        _ALIAS_LOOKUP[term] = frozen


def skills_equivalent(a: str, b: str) -> bool:
    """True if a and b are the same skill, known aliases of each other, or
    share an atomic sub-skill once compound phrases are split (see the
    compound-phrase bug fix note above)."""
    a_l, b_l = a.lower().strip(), b.lower().strip()
    if a_l == b_l:
        return True
    group = _ALIAS_LOOKUP.get(a_l)
    if group and b_l in group:
        return True
    return _phrases_overlap(a_l, b_l)


def score_match(user_skills: list, required_skills: list):
    """Alias-aware replacement for the plain-equality _score_match().
    Same return shape: (score_int, matched_list, missing_list)."""
    if not required_skills:
        return 0, [], []

    matched, missing = [], []
    for req in required_skills:
        if any(skills_equivalent(req, have) for have in user_skills):
            matched.append(req)
        else:
            missing.append(req)

    score = round((len(matched) / len(required_skills)) * 100)
    return score, matched, missing