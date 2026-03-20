from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    neo4j_uri: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_user: str = os.getenv("NEO4J_USER", "neo4j")
    neo4j_password: str = os.getenv("NEO4J_PASSWORD", "please_change_me")
    neo4j_database: str = os.getenv("NEO4J_DATABASE", "neo4j")

    kafka_bootstrap_servers: str = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:19092")
    kafka_connect_url: str = os.getenv("KAFKA_CONNECT_URL", "http://localhost:8083")
    clickstream_topic: str = os.getenv("CLICKSTREAM_TOPIC", "clickstream-events")

    hf_cypher_model: str = os.getenv("HF_CYPHER_MODEL", "google/flan-t5-base")
    hf_embedding_model: str = os.getenv("HF_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:8000")

    vector_index_name: str = "session_summary_embeddings"
    default_top_k: int = 5


settings = Settings()
