from __future__ import annotations

from typing import Any

from app.guardrails import validate_read_only_cypher, safe_fallback_cypher
from app.llm import classify_question, generate_cypher
from app.retrieval import run_vector_search, run_cypher


class GraphAgent:
    def plan(self, question: str) -> dict[str, str]:
        route = classify_question(question)
        return {"route": route, "question": question}

    def run_text_to_cypher(self, question: str) -> dict[str, Any]:
        candidate = generate_cypher(question)
        valid, message = validate_read_only_cypher(candidate)
        query = candidate if valid else safe_fallback_cypher(question)
        rows = run_cypher(query)
        return {
            "mode": "cypher",
            "cypher": query,
            "guardrail": "passed" if valid else f"fallback_used: {message}",
            "summary": f"Returned {len(rows)} row(s) from Neo4j.",
            "rows": rows,
        }

    def run_hybrid(self, question: str) -> dict[str, Any]:
        cypher_result = self.run_text_to_cypher(question)
        vector_result = run_vector_search(question, top_k=3)
        return {
            "mode": "hybrid",
            "summary": "Executed both Cypher and semantic retrieval.",
            "cypher": cypher_result,
            "vector": vector_result,
            "rows": cypher_result.get("rows", []),
        }

    def answer(self, question: str) -> dict[str, Any]:
        plan = self.plan(question)
        route = plan["route"]
        if route == "vector":
            return run_vector_search(question)
        if route == "cypher":
            return self.run_text_to_cypher(question)
        return self.run_hybrid(question)


agent = GraphAgent()
