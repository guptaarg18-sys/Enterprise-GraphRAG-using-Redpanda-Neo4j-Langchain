from __future__ import annotations

from typing import Any

from app.embeddings import embed_text
from app.graph import run_query
from config.settings import settings


def run_vector_search(question: str, top_k: int | None = None) -> dict[str, Any]:
    embedding = embed_text(question)
    query = f"""
    CALL db.index.vector.queryNodes('{settings.vector_index_name}', $top_k, $embedding)
    YIELD node, score
    RETURN node.sessionId AS session_id,
           node.sessionSummary AS session_summary,
           node.converted AS converted,
           score
    ORDER BY score DESC
    """
    rows = run_query(query, {"top_k": top_k or settings.default_top_k, "embedding": embedding})
    return {
        "mode": "vector",
        "summary": f"Returned {len(rows)} semantically similar sessions.",
        "rows": rows,
    }


def run_cypher(query: str) -> list[dict[str, Any]]:
    return run_query(query)
