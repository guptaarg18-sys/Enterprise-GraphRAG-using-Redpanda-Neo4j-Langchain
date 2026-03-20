from __future__ import annotations

import os
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Enterprise GraphRAG Agent", page_icon="📊", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 1rem;}
    .topbar {display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem;}
    .title {font-size:1.7rem;font-weight:700;}
    .chatbox {border:1px solid #d9d9d9;border-radius:18px;padding:14px;margin-bottom:10px;background:#fafafa;}
    .user {background:#eef6ff;}
    .assistant {background:#f7f7f7;}
    .small {font-size:0.85rem;color:#666;}
    </style>
    """,
    unsafe_allow_html=True,
)

view = st.query_params.get("view", "chat")


def api_get(path: str):
    return requests.get(f"{API_BASE}{path}", timeout=60).json()


def api_post(path: str, payload: dict):
    return requests.post(f"{API_BASE}{path}", json=payload, timeout=180).json()


def render_dashboard() -> None:
    st.markdown("<div class='topbar'><div class='title'>Executive Dashboard</div><a href='/?view=chat'>Back to chat</a></div>", unsafe_allow_html=True)

    summary = api_get("/dashboard/summary")
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Events", summary.get("total_events", 0))
    c2.metric("Users", summary.get("total_users", 0))
    c3.metric("Sessions", summary.get("total_sessions", 0))
    c4.metric("Pages", summary.get("total_pages", 0))
    c5.metric("Avg Dwell (ms)", summary.get("avg_dwell_ms", 0))
    c6.metric("Conversion %", summary.get("conversion_rate", 0))

    events_df = pd.DataFrame(api_get("/dashboard/events-over-time"))
    funnel_df = pd.DataFrame(api_get("/dashboard/funnel"))
    top_pages_df = pd.DataFrame(api_get("/dashboard/top-pages"))
    page_conv_df = pd.DataFrame(api_get("/dashboard/page-conversion"))
    ref_conv_df = pd.DataFrame(api_get("/dashboard/referrer-conversion"))
    device_df = pd.DataFrame(api_get("/dashboard/device-mix"))
    country_df = pd.DataFrame(api_get("/dashboard/country-mix"))
    ref_df = pd.DataFrame(api_get("/dashboard/referrer-mix"))
    hourly_df = pd.DataFrame(api_get("/dashboard/hourly-performance"))
    anomaly_df = pd.DataFrame(api_get("/dashboard/anomalies"))

    if not events_df.empty:
        st.subheader("Event Volume Trend")
        st.plotly_chart(px.line(events_df, x="minute_bucket", y="events"), use_container_width=True)

    left, right = st.columns(2)
    if not funnel_df.empty:
        with left:
            st.subheader("Session Funnel")
            st.plotly_chart(px.funnel(funnel_df, x="sessions", y="stage"), use_container_width=True)
    if not top_pages_df.empty:
        with right:
            st.subheader("Top Pages")
            st.plotly_chart(px.bar(top_pages_df, x="page", y="visits", hover_data=["category"]), use_container_width=True)

    left, right = st.columns(2)
    if not page_conv_df.empty:
        with left:
            st.subheader("Page Conversion")
            st.plotly_chart(px.bar(page_conv_df, x="page", y="conversion_rate", hover_data=["sessions", "conversions"]), use_container_width=True)
    if not ref_conv_df.empty:
        with right:
            st.subheader("Referrer Conversion")
            st.plotly_chart(px.bar(ref_conv_df, x="referrer", y="conversion_rate", hover_data=["sessions", "conversions"]), use_container_width=True)

    left, mid, right = st.columns(3)
    if not device_df.empty:
        with left:
            st.subheader("Device Mix")
            st.plotly_chart(px.pie(device_df, names="device", values="events"), use_container_width=True)
    if not country_df.empty:
        with mid:
            st.subheader("Country Mix")
            st.plotly_chart(px.bar(country_df, x="country", y="events"), use_container_width=True)
    if not ref_df.empty:
        with right:
            st.subheader("Referrer Mix")
            st.plotly_chart(px.bar(ref_df, x="referrer", y="events"), use_container_width=True)

    left, right = st.columns(2)
    if not hourly_df.empty:
        with left:
            st.subheader("Hourly Performance")
            st.plotly_chart(px.line(hourly_df, x="hour", y="events", hover_data=["avg_dwell_ms", "revenue"]), use_container_width=True)
    if not anomaly_df.empty:
        with right:
            st.subheader("Volume Anomalies")
            st.dataframe(anomaly_df, use_container_width=True)


def render_chat() -> None:
    st.markdown("<div class='topbar'><div class='title'>Enterprise GraphRAG Clickstream Agent</div><a href='/?view=dashboard'>See the dashboard</a></div>", unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        cls = "user" if msg["role"] == "user" else "assistant"
        st.markdown(f"<div class='chatbox {cls}'><b>{msg['role'].title()}</b><br>{msg['content']}</div>", unsafe_allow_html=True)
        if msg.get("cypher"):
            with st.expander("Generated Cypher"):
                st.code(msg["cypher"], language="sql")
        if msg.get("data"):
            st.dataframe(pd.DataFrame(msg["data"]), use_container_width=True)
        if msg.get("vector"):
            with st.expander("Semantic matches"):
                st.dataframe(pd.DataFrame(msg["vector"]), use_container_width=True)

    prompt = st.chat_input("Ask about live behavior, trends, conversions, similar sessions, or top pages...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        result = api_post("/chat", {"question": prompt})
        assistant_message = {
            "role": "assistant",
            "content": result.get("summary", "Done"),
            "cypher": result.get("cypher") if result.get("mode") == "cypher" else result.get("cypher", {}).get("cypher") if result.get("mode") == "hybrid" else None,
            "data": result.get("rows", []),
            "vector": result.get("vector", {}).get("rows") if result.get("mode") == "hybrid" else None,
        }
        st.session_state.messages.append(assistant_message)
        st.rerun()


if view == "dashboard":
    render_dashboard()
else:
    render_chat()
