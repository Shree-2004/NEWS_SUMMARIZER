"""
Simple Streamlit app to view articles directly from PostgreSQL
Bypasses the backend API to avoid timeouts
"""

import streamlit as st
import pandas as pd
from backend.database import DatabaseManager
from datetime import datetime, timedelta

st.set_page_config(page_title="News Articles - Direct DB View", layout="wide")

st.title("📰 News Articles (Direct Database View)")
st.caption("Viewing articles directly from PostgreSQL")

# Initialize database
@st.cache_resource
def get_db():
    return DatabaseManager()

db = get_db()

# Sidebar filters
st.sidebar.header("Filters")
hours = st.sidebar.slider("Time Range (hours)", 6, 168, 48)
limit = st.sidebar.slider("Max Articles", 10, 200, 50)

# Fetch articles
since = datetime.utcnow() - timedelta(hours=hours)
articles = db.get_articles(limit=limit, since=since)

st.success(f"📚 Found {len(articles)} articles")

if articles:
    # Display as dataframe
    df = pd.DataFrame(articles)
    
    # Select columns to display
    display_cols = ['id', 'title', 'source', 'category', 'bias_score', 'sentiment', 'published_at']
    available_cols = [col for col in display_cols if col in df.columns]
    
    st.dataframe(df[available_cols], use_container_width=True, height=600)
    
    # Show details for selected article
    st.subheader("Article Details")
    article_id = st.selectbox("Select Article ID", df['id'].tolist())
    
    selected = df[df['id'] == article_id].iloc[0]
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"### {selected['title']}")
        st.caption(f"**Source:** {selected['source']} | **Published:** {selected['published_at']}")
        
        if 'summary' in selected and selected['summary']:
            st.write("**Summary:**")
            st.write(selected['summary'])
        
        if 'content' in selected and selected['content']:
            with st.expander("Full Content"):
                st.write(selected['content'])
    
    with col2:
        st.metric("Bias Score", f"{selected.get('bias_score', 'N/A')}")
        st.metric("Sentiment", f"{selected.get('sentiment', 'N/A')}")
        st.metric("Category", selected.get('category', 'N/A'))
        st.metric("Cluster ID", selected.get('cluster_id', 'N/A'))

else:
    st.warning("No articles found in database")
    st.info("Try clicking 'Fetch New Articles' in the main dashboard or wait for processing to complete")
