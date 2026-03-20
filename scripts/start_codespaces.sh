#!/usr/bin/env bash
set -euo pipefail

echo "Starting Docker services..."
docker compose up -d --build

echo "Waiting for services to stabilize..."
sleep 20

echo "Initializing Neo4j schema..."
python scripts/init_neo4j.py

echo "Registering Neo4j sink connector..."
python scripts/register_connector.py || true

echo
cat <<MSG
Base platform is up.

Now run these in separate terminals for live data:
  python scripts/generate_clickstream.py
  python scripts/enrich_and_embed.py

Open forwarded ports:
  8501 -> Streamlit UI
  8000 -> FastAPI docs
  7474 -> Neo4j Browser
  8080 -> Redpanda Console
MSG
