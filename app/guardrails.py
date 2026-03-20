from __future__ import annotations

import re
from typing import Final

SAFE_PREFIXES: Final[tuple[str, ...]] = (
    "MATCH",
    "OPTIONAL MATCH",
    "WITH",
    "UNWIND",
)

FORBIDDEN = re.compile(
    r"\b(CREATE|MERGE|DELETE|DETACH|SET|REMOVE|DROP|LOAD\s+CSV|CALL\s+dbms|CALL\s+apoc|ALTER|RENAME)\b",
    re.I,
)

REQUIRED_RETURN = re.compile(r"\bRETURN\b", re.I)
COMMENT_TOKENS = re.compile(r"(--|/\*|\*/)")


def validate_read_only_cypher(query: str) -> tuple[bool, str]:
    compact = (query or "").strip()
    if not compact:
        return False, "Empty Cypher query."
    if COMMENT_TOKENS.search(compact):
        return False, "Comments are not allowed in generated Cypher."
    if FORBIDDEN.search(compact):
        return False, "Generated Cypher contains forbidden write or admin operations."
    if not REQUIRED_RETURN.search(compact):
        return False, "Cypher must include a RETURN clause."
    if not compact.upper().startswith(SAFE_PREFIXES):
        return False, "Cypher must start with a read-only clause."
    return True, "ok"


def safe_fallback_cypher(question: str) -> str:
    q = question.lower()
    if "conversion" in q and "referrer" in q:
        return (
            "MATCH (s:Session)-[:HAS_EVENT]->(e:Event) "
            "WITH e.referrer AS referrer, count(DISTINCT s) AS sessions, "
            "sum(CASE WHEN s.converted = true THEN 1 ELSE 0 END) AS conversions "
            "RETURN referrer, sessions, conversions, round(100.0 * conversions / sessions, 2) AS conversion_rate "
            "ORDER BY conversion_rate DESC LIMIT 10"
        )
    if "device" in q:
        return (
            "MATCH (e:Event) "
            "RETURN e.device AS device, count(*) AS events "
            "ORDER BY events DESC LIMIT 10"
        )
    if "country" in q:
        return (
            "MATCH (e:Event) "
            "RETURN e.country AS country, count(*) AS events "
            "ORDER BY events DESC LIMIT 10"
        )
    if "top page" in q or "most visited" in q:
        return (
            "MATCH (:Event)-[:ON_PAGE]->(p:Page) "
            "RETURN p.url AS page, p.category AS category, count(*) AS visits "
            "ORDER BY visits DESC LIMIT 10"
        )
    return (
        "MATCH (s:Session) "
        "RETURN count(s) AS total_sessions, "
        "sum(CASE WHEN s.converted = true THEN 1 ELSE 0 END) AS converted_sessions "
        "LIMIT 25"
    )
