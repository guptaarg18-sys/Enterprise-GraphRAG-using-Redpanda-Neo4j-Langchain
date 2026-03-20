from __future__ import annotations

import requests
from config.settings import settings

connector_payload = {
    "name": "neo4j-clickstream-sink",
    "config": {
        "connector.class": "streams.kafka.connect.sink.Neo4jSinkConnector",
        "tasks.max": "1",
        "topics": settings.clickstream_topic,
        "key.converter": "org.apache.kafka.connect.storage.StringConverter",
        "value.converter": "org.apache.kafka.connect.json.JsonConverter",
        "value.converter.schemas.enable": "false",
        "errors.tolerance": "all",
        "errors.log.enable": "true",
        "errors.log.include.messages": "true",
        "neo4j.server.uri": settings.neo4j_uri,
        "neo4j.authentication.type": "BASIC",
        "neo4j.authentication.basic.username": settings.neo4j_user,
        "neo4j.authentication.basic.password": settings.neo4j_password,
        "neo4j.topic.cypher.clickstream-events": """
            MERGE (u:User {userId: event.userId})
            ON CREATE SET u.firstSeen = event.timestamp
            SET u.lastSeen = event.timestamp
            MERGE (s:Session {sessionId: event.sessionId})
            ON CREATE SET s.startedAt = event.timestamp
            SET s.endedAt = event.timestamp,
                s.converted = coalesce(s.converted, false) OR event.eventType = 'purchase'
            MERGE (e:Event {eventId: event.eventId})
            SET e.eventType = event.eventType,
                e.timestamp = event.timestamp,
                e.referrer = event.referrer,
                e.device = event.device,
                e.country = event.country,
                e.dwellMs = event.dwellMs,
                e.revenue = event.revenue,
                e.campaign = event.campaign,
                e.eventText = event.eventText
            MERGE (p:Page {url: event.url})
            SET p.category = event.category
            MERGE (u)-[:HAS_SESSION]->(s)
            MERGE (s)-[:HAS_EVENT]->(e)
            MERGE (e)-[:ON_PAGE]->(p)
        """,
    },
}

resp = requests.post(f"{settings.kafka_connect_url}/connectors", json=connector_payload, timeout=60)
print(resp.status_code)
print(resp.text)
