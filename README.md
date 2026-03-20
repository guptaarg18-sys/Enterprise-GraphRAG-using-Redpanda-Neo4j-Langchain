# Enterprise Real-Time Clickstream GraphRAG Platform

This project is an **enterprise-grade local starter kit** for a real-time clickstream analytics and GraphRAG system.

It upgrades the earlier prototype with:
- **Redpanda** instead of Kafka + ZooKeeper for a lighter local streaming stack
- **Kafka Connect + Neo4j Connector** for streaming writes into Neo4j
- **Neo4j** as both the graph store and vector store
- **strong Cypher guardrails** before any LLM-generated query is executed
- **hybrid retrieval**: text-to-Cypher, vector similarity, and blended mode
- **Dockerized one-command startup** for infra + API + UI
- **richer executive dashboard** with funnels, trend lines, conversion signals, referrer mix, geography, and anomalies
- **optional LangChain integration module** for teams that want a more formal orchestration layer

## Architecture

```text
Synthetic Clickstream Producer --> Redpanda --> Kafka Connect --> Neo4j Graph
                                       \--> Enricher/Embedder --> Session summaries + vectors --> Neo4j vector index

Streamlit UI --> FastAPI --> Guardrails + Router --> [Cypher | Vector | Hybrid] --> Neo4j
                                    |
                                    +--> Dashboard APIs --> Neo4j analytics queries
```

## Core capabilities

1. Generates realistic clickstream events in real time.
2. Streams events to Redpanda.
3. Uses Kafka Connect with the Neo4j Connector sink to continuously write graph data into Neo4j.
4. Enriches sessions with semantic summaries and vector embeddings.
5. Lets the user ask questions through a ChatGPT-like UI.
6. Routes the question to:
   - **Cypher retrieval** for KPI, trend, and graph questions
   - **vector search** for semantic exploration
   - **hybrid retrieval** when both are useful
7. Opens a business dashboard from the top-right button for live analytics.

## Enterprise upgrades included here

### 1) Better orchestration
- Structured router
- Intent classification
- Query planning metadata
- Optional `app/langchain_agent.py` for LangChain-based extension

### 2) Better Cypher guardrails
- allow-listed clauses only
- forbidden write/admin operations blocked
- schema-constrained prompt
- fallback query library for common analytics questions
- server-side validation before execution

### 3) Redpanda-based local streaming
- simpler than Kafka + ZooKeeper for local/dev
- Redpanda Console included for topic inspection
- Kafka Connect retained because the Neo4j sink connector runs in Kafka Connect

### 4) One-command startup
```bash
docker compose up -d --build
```
This starts:
- Neo4j
- Redpanda
- Redpanda Console
- Kafka Connect
- FastAPI app
- Streamlit UI

### 5) Richer dashboard
- KPI cards
- events over time
- session funnel
- top pages
- device mix
- country mix
- referrer mix
- hourly performance
- conversion rate
- simple anomaly detection over event volume

## Quick start

### 1) Prepare environment
```bash
cp .env.example .env
```

### 2) Put the Neo4j Kafka connector JAR in the plugins folder
Place the Neo4j Connector for Kafka self-contained JAR into:
```text
./plugins
```

### 3) Start everything
```bash
docker compose up -d --build
```

### 4) Initialize Neo4j schema and vector index
```bash
python scripts/init_neo4j.py
```

### 5) Register the sink connector
```bash
python scripts/register_connector.py
```

### 6) Start streaming and enrichment
In separate terminals on the host, or run them as separate services later:
```bash
python scripts/generate_clickstream.py
python scripts/enrich_and_embed.py
```

### 7) Open the system
- Chat UI: `http://localhost:8501`
- API docs: `http://localhost:8000/docs`
- Redpanda Console: `http://localhost:8080`
- Neo4j Browser: `http://localhost:7474`


## GitHub Codespaces setup

This repo is prepped for GitHub Codespaces.

### Steps
1. Upload this folder to GitHub as a repository.
2. Open the repo in **Codespaces**.
3. Wait for the dev container to finish installing Python dependencies.
4. Put the **Neo4j Kafka Connector self-contained JAR** into `plugins/`.
5. Run:
   ```bash
   bash scripts/start_codespaces.sh
   ```
6. In two additional terminals, start the live workers:
   ```bash
   python scripts/generate_clickstream.py
   python scripts/enrich_and_embed.py
   ```

### Forwarded ports in Codespaces
- `8501` Streamlit UI
- `8000` FastAPI docs
- `7474` Neo4j Browser
- `8080` Redpanda Console
- `8083` Kafka Connect

### Included environment file
A ready-to-use `.env` file is already included for Codespaces/local Docker use.

## Suggested questions to test
- `Show total events, users, sessions and conversion rate`
- `Which pages are contributing most to conversions?`
- `What is the device mix for the latest sessions?`
- `Find sessions similar to users who visited pricing and contact pages`
- `Show country-level engagement trend`
- `Which referrers bring the highest converting traffic?`
- `Why is mobile conversion lower than desktop?`

## Main directories

```text
app/
  agent.py              # routing + orchestration
  api.py                # FastAPI endpoints
  analytics.py          # dashboard queries
  dashboard_queries.py  # business insight query library
  embeddings.py         # local embedding model
  guardrails.py         # Cypher validation and safety
  graph.py              # Neo4j access layer
  langchain_agent.py    # optional LangChain orchestration example
  llm.py                # local open-source model wrapper
  retrieval.py          # vector/cypher/hybrid retrieval
  ui.py                 # Streamlit chat + dashboard

scripts/
  generate_clickstream.py
  enrich_and_embed.py
  init_neo4j.py
  register_connector.py
  bootstrap_demo.sh
```

## Production hardening you can add next
- Schema Registry / protobuf / Avro contracts
- DLQ and retry policies
- Prometheus + Grafana + OpenTelemetry
- SSO / RBAC / JWT / tenant isolation
- row-level authorization filters
- model serving via vLLM / TGI / Ollama
- offline eval set for Cypher quality
- guardrail policy pack for domain-specific safe querying
- CI/CD and test containers
