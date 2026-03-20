from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.agent import agent
from app import analytics

app = FastAPI(title="Enterprise GraphRAG Clickstream API", version="2.0.0")


class ChatRequest(BaseModel):
    question: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest) -> dict:
    return agent.answer(req.question)


@app.get("/dashboard/summary")
def dashboard_summary() -> dict:
    return analytics.kpi_snapshot()


@app.get("/dashboard/events-over-time")
def dashboard_events_over_time() -> list[dict]:
    return analytics.events_over_time().to_dict(orient="records")


@app.get("/dashboard/top-pages")
def dashboard_top_pages() -> list[dict]:
    return analytics.top_pages().to_dict(orient="records")


@app.get("/dashboard/device-mix")
def dashboard_device_mix() -> list[dict]:
    return analytics.device_mix().to_dict(orient="records")


@app.get("/dashboard/country-mix")
def dashboard_country_mix() -> list[dict]:
    return analytics.country_mix().to_dict(orient="records")


@app.get("/dashboard/referrer-mix")
def dashboard_referrer_mix() -> list[dict]:
    return analytics.referrer_mix().to_dict(orient="records")


@app.get("/dashboard/funnel")
def dashboard_funnel() -> list[dict]:
    return analytics.funnel().to_dict(orient="records")


@app.get("/dashboard/hourly-performance")
def dashboard_hourly_performance() -> list[dict]:
    return analytics.hourly_performance().to_dict(orient="records")


@app.get("/dashboard/page-conversion")
def dashboard_page_conversion() -> list[dict]:
    return analytics.page_conversion().to_dict(orient="records")


@app.get("/dashboard/referrer-conversion")
def dashboard_referrer_conversion() -> list[dict]:
    return analytics.referrer_conversion().to_dict(orient="records")


@app.get("/dashboard/anomalies")
def dashboard_anomalies() -> list[dict]:
    return analytics.anomalies().to_dict(orient="records")
