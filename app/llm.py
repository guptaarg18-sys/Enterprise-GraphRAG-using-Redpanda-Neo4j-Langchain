from __future__ import annotations

import re
from functools import lru_cache
from transformers import pipeline
from config.settings import settings


SCHEMA_DESCRIPTION = """
Graph schema:
(:User {userId, firstSeen, lastSeen})
(:Session {sessionId, startedAt, endedAt, sessionSummary, summaryEmbedding, converted})
(:Event {eventId, eventType, timestamp, referrer, device, country, dwellMs, revenue, campaign})
(:Page {url, category})
Relationships:
(:User)-[:HAS_SESSION]->(:Session)
(:Session)-[:HAS_EVENT]->(:Event)
(:Event)-[:ON_PAGE]->(:Page)
""".strip()


@lru_cache(maxsize=1)
def generator():
    return pipeline(
        task="text2text-generation",
        model=settings.hf_cypher_model,
        max_new_tokens=220,
    )


def classify_question(question: str) -> str:
    q = question.lower()
    if any(k in q for k in ["similar", "semantic", "closest", "like these sessions", "related"]):
        return "vector"
    if any(k in q for k in ["count", "trend", "top", "mix", "rate", "conversion", "funnel", "dashboard"]):
        return "cypher"
    return "hybrid"


def generate_cypher(question: str) -> str:
    prompt = f"""
You are a Neo4j Cypher expert.
Use only read-only Cypher.
Return only the query.
{SCHEMA_DESCRIPTION}
Rules:
- Never use CREATE, MERGE, DELETE, SET, REMOVE, DROP, LOAD CSV, CALL dbms, CALL apoc.
- Use MATCH, OPTIONAL MATCH, WHERE, WITH, RETURN, ORDER BY, LIMIT, UNWIND only.
- Always alias returned fields with readable names.
- Use LIMIT 25 unless a smaller limit is obvious.
Question: {question}
Cypher:
""".strip()
    result = generator()(prompt, truncation=True)[0]["generated_text"].strip()
    return re.sub(r"^```.*?\n|```$", "", result, flags=re.S).strip()
