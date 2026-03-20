from __future__ import annotations

import pandas as pd
import numpy as np
from app.graph import run_query
from app.dashboard_queries import QUERIES


def _df(name: str) -> pd.DataFrame:
    return pd.DataFrame(run_query(QUERIES[name]))


def kpi_snapshot() -> dict:
    rows = run_query(QUERIES["kpis"])
    if not rows:
        return {}
    row = rows[0]
    sessions = row.get("total_sessions") or 0
    converted = row.get("converted_sessions") or 0
    row["conversion_rate"] = round((100.0 * converted / sessions), 2) if sessions else 0.0
    return row


def events_over_time() -> pd.DataFrame:
    return _df("events_over_time")


def top_pages() -> pd.DataFrame:
    return _df("top_pages")


def device_mix() -> pd.DataFrame:
    return _df("device_mix")


def country_mix() -> pd.DataFrame:
    return _df("country_mix")


def referrer_mix() -> pd.DataFrame:
    return _df("referrer_mix")


def funnel() -> pd.DataFrame:
    raw = _df("funnel")
    if raw.empty:
        return pd.DataFrame(columns=["stage", "sessions"])
    row = raw.iloc[0].to_dict()
    return pd.DataFrame(
        [
            {"stage": "Viewed", "sessions": row.get("viewed", 0)},
            {"stage": "Clicked CTA", "sessions": row.get("clicked_cta", 0)},
            {"stage": "Started Form", "sessions": row.get("started_form", 0)},
            {"stage": "Purchased", "sessions": row.get("purchased", 0)},
        ]
    )


def hourly_performance() -> pd.DataFrame:
    return _df("hourly_performance")


def page_conversion() -> pd.DataFrame:
    return _df("page_conversion")


def referrer_conversion() -> pd.DataFrame:
    return _df("referrer_conversion")


def anomalies() -> pd.DataFrame:
    df = events_over_time()
    if df.empty or len(df) < 5:
        return pd.DataFrame(columns=["minute_bucket", "events", "z_score"])
    series = df["events"].astype(float)
    std = series.std(ddof=0)
    if std == 0:
        df["z_score"] = 0.0
        return df[df["z_score"].abs() >= 2.0]
    df["z_score"] = ((series - series.mean()) / std).round(2)
    return df[df["z_score"].abs() >= 2.0].sort_values("z_score", ascending=False)
