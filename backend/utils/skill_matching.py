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
"""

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
    """True if a and b are the same skill, or known aliases of each other."""
    a_l, b_l = a.lower().strip(), b.lower().strip()
    if a_l == b_l:
        return True
    group = _ALIAS_LOOKUP.get(a_l)
    return bool(group and b_l in group)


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
