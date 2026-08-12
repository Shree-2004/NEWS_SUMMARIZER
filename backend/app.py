"""
Streamlit dashboard for News Bias Analyzer (local dev).
Place this file in the project root (same level as backend/).
Run: streamlit run streamlit_app.py
"""

import streamlit as st
import requests
from urllib.parse import urljoin
from typing import List, Dict
from datetime import datetime
import pandas as pd

# ---------- Config ----------
API_BASE = st.secrets.get("API_BASE", "http://127.0.0.1:8000/")  # or use st.secrets
TIMEOUT = 8
# ----------------------------

st.set_page_config(page_title="News Bias Analyzer", layout="wide", initial_sidebar_state="expanded")

# Helper: call backend
def api_get(path: str, params: dict = None):
    try:
        resp = requests.get(urljoin(API_BASE, path), params=params or {}, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"API GET error: {e}")
        return None

def api_post(path: str, data: dict = None):
    try:
        resp = requests.post(urljoin(API_BASE, path), json=data or {}, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"API POST error: {e}")
        return None

# Sidebar controls
st.sidebar.title("Controls")
st.sidebar.markdown("**Backend**")
st.sidebar.write(API_BASE)
if st.sidebar.button("Health check"):
    health = api_get("health")
    if health:
        st.sidebar.success(f"OK — DB: {health.get('database')} — {health.get('timestamp')}")
    else:
        st.sidebar.error("Health check failed (see errors above).")

st.sidebar.markdown("---")
hours = st.sidebar.slider("Article window (hours)", min_value=1, max_value=168, value=48)
limit = st.sidebar.slider("Max articles", min_value=5, max_value=200, value=50)
source_filter = st.sidebar.text_input("Filter source (exact)", value="")
category_filter = st.sidebar.text_input("Filter category", value="")

if st.sidebar.button("Trigger ingestion"):
    res = api_post("ingest", data={"categories": None})
    if res:
        st.sidebar.info("Ingestion started (background).")

st.sidebar.markdown("---")
st.sidebar.markdown("Developer")
st.sidebar.caption("Tip: run `uvicorn backend.main:app --reload` before using this dashboard.")

# Main layout
st.title("📰 News Bias Analyzer")
st.write("A compact UI for browsing articles, clusters and comparing bias across outlets. Data fetched from local FastAPI backend.")

tabs = st.tabs(["Articles", "Clusters", "Compare cluster", "Summary & Stats"])

# --- Articles tab
with tabs[0]:
    st.header("Recent Articles")
    cols = st.columns([1, 0.3, 0.3, 0.2])
    with cols[0]:
        st.markdown("**Title**")
    with cols[1]:
        st.markdown("**Source**")
    with cols[2]:
        st.markdown("**Category**")
    with cols[3]:
        st.markdown("**Bias**")

    params = {"limit": limit, "hours": hours}
    if source_filter:
        params["source"] = source_filter
    if category_filter:
        params["category"] = category_filter

    articles = api_get("articles", params=params) or []
    if not articles:
        st.info("No articles returned. Check backend & DB.")
    else:
        # show as rows (compact)
        for a in articles:
            title = a.get("title", "—")
            source = a.get("source", "—")
            category = a.get("category", "—")
            bias = a.get("bias_score", None)
            url = a.get("url", "")
            published = a.get("published_at")
            summary = a.get("summary") or a.get("content", "")[:400]

            c1, c2, c3, c4 = st.columns([1, 0.3, 0.3, 0.2])
            with c1:
                st.markdown(f"**[{title}]({url})**")
                st.caption(f"{published} — {a.get('language','?')} — words: {a.get('word_count','?')}")
                st.write(summary)
            with c2:
                st.write(source)
            with c3:
                st.write(category)
            with c4:
                if bias is None:
                    st.write("-")
                else:
                    st.metric(label="Bias", value=f"{bias:.2f}")

            st.divider()

# --- Clusters tab
with tabs[1]:
    st.header("Clusters (stories)")
    clusters = api_get("clusters", params={"hours": hours}) or []
    st.write(f"{len(clusters)} clusters")
    # show top N clusters with representative title and article count
    for c in clusters[:50]:
        cid = c.get("cluster_id")
        rep = c.get("representative_title", "")
        count = c.get("article_count", 0)
        with st.expander(f"{rep} — {count} articles"):
            for art in c.get("articles", [])[:10]:
                st.markdown(f"- **[{art.get('title')}]({art.get('url')})** — {art.get('source')} — bias: {art.get('bias_score')}")

# --- Compare cluster (bias distribution)
with tabs[2]:
    st.header("Compare coverage within a cluster")
    cluster_id = st.text_input("Enter cluster_id to compare", value="")
    if st.button("Load cluster comparison"):
        if not cluster_id:
            st.warning("Enter cluster_id from clusters tab.")
        else:
            comp = api_get(f"compare/{cluster_id}")
            if comp:
                st.subheader("Bias distribution")
                df = pd.json_normalize(comp["articles"])
                if not df.empty:
                    st.bar_chart(df.set_index("source")["bias_score"])
                    st.dataframe(df[["title", "source", "bias_score", "sentiment"]])
                else:
                    st.info("No articles in cluster or no bias scores available.")
            else:
                st.error("Cluster not found or API error.")

# --- Summary & Stats
with tabs[3]:
    st.header("Quick Stats")
    stats = api_get("categories")
    if stats:
        df_stats = pd.DataFrame(stats)
        st.table(df_stats.set_index("id"))
    else:
        st.info("No category stats available.")

st.caption(f"API base: {API_BASE} · Loaded at {datetime.utcnow().isoformat()} UTC")
