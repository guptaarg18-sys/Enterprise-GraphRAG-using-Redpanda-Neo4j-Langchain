from __future__ import annotations

import json
import random
import time
import uuid
from datetime import datetime, timezone

from kafka import KafkaProducer
from config.settings import settings

producer = KafkaProducer(
    bootstrap_servers=settings.kafka_bootstrap_servers,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

USERS = [f"user-{i:04d}" for i in range(1, 501)]
PAGES = [
    {"url": "/", "category": "home"},
    {"url": "/pricing", "category": "conversion"},
    {"url": "/products/graph-rag", "category": "product"},
    {"url": "/products/streaming", "category": "product"},
    {"url": "/blog/neo4j-clickstream", "category": "content"},
    {"url": "/blog/real-time-pipelines", "category": "content"},
    {"url": "/contact", "category": "conversion"},
    {"url": "/demo-request", "category": "conversion"},
]
EVENT_TYPES = ["page_view", "click", "scroll", "cta_click", "form_start", "purchase"]
DEVICES = ["mobile", "desktop", "tablet"]
COUNTRIES = ["India", "USA", "Germany", "UAE", "Singapore", "UK"]
REFERRERS = ["google", "linkedin", "direct", "newsletter", "partner", "x"]
CAMPAIGNS = ["spring_launch", "retargeting", "webinar_push", "brand_awareness", "organic_none"]


def choose_event_type(url: str) -> str:
    if url in {"/contact", "/demo-request"} and random.random() < 0.18:
        return random.choice(["form_start", "purchase"])
    if url == "/pricing" and random.random() < 0.15:
        return "cta_click"
    return random.choices(EVENT_TYPES, weights=[50, 18, 14, 8, 6, 4], k=1)[0]


while True:
    session_id = str(uuid.uuid4())
    user_id = random.choice(USERS)
    referrer = random.choice(REFERRERS)
    device = random.choice(DEVICES)
    country = random.choice(COUNTRIES)
    campaign = random.choice(CAMPAIGNS)

    for _ in range(random.randint(2, 6)):
        page = random.choice(PAGES)
        event_type = choose_event_type(page["url"])
        revenue = round(random.uniform(49, 499), 2) if event_type == "purchase" else 0.0
        payload = {
            "eventId": str(uuid.uuid4()),
            "userId": user_id,
            "sessionId": session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "eventType": event_type,
            "url": page["url"],
            "category": page["category"],
            "referrer": referrer,
            "device": device,
            "country": country,
            "campaign": campaign,
            "dwellMs": random.randint(200, 12000),
            "revenue": revenue,
            "eventText": f"{event_type} on {page['url']} from {country} via {device} referrer {referrer} campaign {campaign}",
        }
        producer.send(settings.clickstream_topic, payload)
        print(f"sent: {payload}")
        time.sleep(0.25)

    producer.flush()
