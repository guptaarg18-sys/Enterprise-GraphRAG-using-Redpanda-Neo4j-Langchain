#!/usr/bin/env bash
set -e
cp -n .env.example .env || true
docker compose up -d --build
python scripts/init_neo4j.py
python scripts/register_connector.py
