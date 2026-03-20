from __future__ import annotations

import json
from collections import defaultdict
from kafka import KafkaConsumer

from app.embeddings import embed_text
from app.graph import run_write
from config.settings import settings

consumer = KafkaConsumer(
    settings.clickstream_topic,
    bootstrap_servers=settings.kafka_bootstrap_servers,
    value_deserializer=lambda v: json.loads(v.decode("utf-8")),
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="clickstream-enricher-enterprise",
)

BUFFER: dict[str, list[dict]] = defaultdict(list)

UPSERT_SESSION = """
MERGE (s:Session {sessionId: $session_id})
SET s.sessionSummary = $summary,
    s.summaryEmbedding = $embedding,
    s.converted = $converted
"""

for message in consumer:
    event = message.value
    sid = event["sessionId"]
    BUFFER[sid].append(event)
    recent = BUFFER[sid][-8:]
    summary = " | ".join(
        f"{e['eventType']} on {e['url']} via {e['device']} from {e['country']} dwell {e['dwellMs']}ms referrer {e['referrer']} campaign {e['campaign']}"
        for e in recent
    )
    embedding = embed_text(summary)
    converted = any(e["eventType"] == "purchase" for e in recent)
    run_write(
        UPSERT_SESSION,
        {"session_id": sid, "summary": summary, "embedding": embedding, "converted": converted},
    )
    print(f"embedded session {sid}")
