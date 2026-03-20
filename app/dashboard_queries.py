from __future__ import annotations

QUERIES = {
    "kpis": """
        MATCH (e:Event)
        OPTIONAL MATCH (u:User)
        OPTIONAL MATCH (s:Session)
        OPTIONAL MATCH (p:Page)
        RETURN count(DISTINCT e) AS total_events,
               count(DISTINCT u) AS total_users,
               count(DISTINCT s) AS total_sessions,
               count(DISTINCT p) AS total_pages,
               sum(CASE WHEN s.converted = true THEN 1 ELSE 0 END) AS converted_sessions,
               round(avg(toFloat(e.dwellMs)), 2) AS avg_dwell_ms
    """,
    "events_over_time": """
        MATCH (e:Event)
        WITH substring(e.timestamp, 0, 16) AS minute_bucket, count(*) AS events
        RETURN minute_bucket, events
        ORDER BY minute_bucket
    """,
    "top_pages": """
        MATCH (:Event)-[:ON_PAGE]->(p:Page)
        RETURN p.url AS page, p.category AS category, count(*) AS visits
        ORDER BY visits DESC LIMIT 10
    """,
    "device_mix": """
        MATCH (e:Event)
        RETURN e.device AS device, count(*) AS events
        ORDER BY events DESC
    """,
    "country_mix": """
        MATCH (e:Event)
        RETURN e.country AS country, count(*) AS events
        ORDER BY events DESC LIMIT 10
    """,
    "referrer_mix": """
        MATCH (e:Event)
        RETURN e.referrer AS referrer, count(*) AS events
        ORDER BY events DESC LIMIT 10
    """,
    "hourly_performance": """
        MATCH (e:Event)
        WITH substring(e.timestamp, 11, 2) AS hour,
             count(*) AS events,
             round(avg(toFloat(e.dwellMs)), 2) AS avg_dwell_ms,
             sum(toFloat(coalesce(e.revenue, 0))) AS revenue
        RETURN hour, events, avg_dwell_ms, revenue
        ORDER BY hour
    """,
    "funnel": """
        MATCH (s:Session)-[:HAS_EVENT]->(e:Event)
        WITH s,
             max(CASE WHEN e.eventType = 'page_view' THEN 1 ELSE 0 END) AS viewed,
             max(CASE WHEN e.eventType = 'cta_click' THEN 1 ELSE 0 END) AS clicked_cta,
             max(CASE WHEN e.eventType = 'form_start' THEN 1 ELSE 0 END) AS started_form,
             max(CASE WHEN e.eventType = 'purchase' THEN 1 ELSE 0 END) AS purchased
        RETURN sum(viewed) AS viewed,
               sum(clicked_cta) AS clicked_cta,
               sum(started_form) AS started_form,
               sum(purchased) AS purchased
    """,
    "page_conversion": """
        MATCH (s:Session)-[:HAS_EVENT]->(:Event)-[:ON_PAGE]->(p:Page)
        WITH p.url AS page,
             count(DISTINCT s) AS sessions,
             sum(CASE WHEN s.converted = true THEN 1 ELSE 0 END) AS conversions
        RETURN page, sessions, conversions,
               round(100.0 * conversions / sessions, 2) AS conversion_rate
        ORDER BY conversion_rate DESC, sessions DESC LIMIT 10
    """,
    "referrer_conversion": """
        MATCH (s:Session)-[:HAS_EVENT]->(e:Event)
        WITH e.referrer AS referrer,
             count(DISTINCT s) AS sessions,
             sum(CASE WHEN s.converted = true THEN 1 ELSE 0 END) AS conversions
        RETURN referrer, sessions, conversions,
               round(100.0 * conversions / sessions, 2) AS conversion_rate
        ORDER BY conversion_rate DESC LIMIT 10
    """,
}
