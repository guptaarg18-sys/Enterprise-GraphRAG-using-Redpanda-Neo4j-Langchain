from __future__ import annotations

from app.graph import run_write

STATEMENTS = [
    "CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.userId IS UNIQUE",
    "CREATE CONSTRAINT session_id IF NOT EXISTS FOR (s:Session) REQUIRE s.sessionId IS UNIQUE",
    "CREATE CONSTRAINT event_id IF NOT EXISTS FOR (e:Event) REQUIRE e.eventId IS UNIQUE",
    "CREATE CONSTRAINT page_url IF NOT EXISTS FOR (p:Page) REQUIRE p.url IS UNIQUE",
    "CREATE INDEX event_timestamp IF NOT EXISTS FOR (e:Event) ON (e.timestamp)",
    "CREATE INDEX event_type IF NOT EXISTS FOR (e:Event) ON (e.eventType)",
    "CREATE VECTOR INDEX session_summary_embeddings IF NOT EXISTS FOR (s:Session) ON (s.summaryEmbedding) OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}",
]

for statement in STATEMENTS:
    run_write(statement)
    print(f"executed: {statement}")

print("Neo4j schema initialization completed.")
