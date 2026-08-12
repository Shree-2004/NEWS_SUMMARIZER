"""
Modern News Bias Analyzer Dashboard
Clean, intuitive UI for browsing and analyzing news articles
"""

import streamlit as st
import requests
from datetime import datetime
import pandas as pd
from typing import Optional

# ==================== CONFIG ====================
API_BASE = "http://127.0.0.1:8000"
TIMEOUT = 10

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="News Bias Analyzer",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS ====================
st.markdown("""
<style>
    /* Main styling */
    .main {
        padding: 2rem;
    }
    
    /* Card styling */
    .news-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #4CAF50;
        transition: all 0.3s ease;
    }
    
    .news-card:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        transform: translateY(-2px);
    }
    
    /* Bias indicator */
    .bias-left {
        color: #2196F3;
        font-weight: bold;
    }
    
    .bias-neutral {
        color: #4CAF50;
        font-weight: bold;
    }
    
    .bias-right {
        color: #FF5722;
        font-weight: bold;
    }
    
    /* Stats cards */
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: bold;
        margin: 0;
    }
    
    .stat-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    
    /* Header */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    /* Category badges */
    .category-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        margin-right: 0.5rem;
    }
    
    .cat-politics { background: #e3f2fd; color: #1976d2; }
    .cat-business { background: #f3e5f5; color: #7b1fa2; }
    .cat-technology { background: #e8f5e9; color: #388e3c; }
    .cat-sports { background: #fff3e0; color: #f57c00; }
    .cat-health { background: #fce4ec; color: #c2185b; }
    .cat-science { background: #e0f2f1; color: #00796b; }
    .cat-entertainment { background: #fff9c4; color: #f57f17; }
</style>
""", unsafe_allow_html=True)

# ==================== HELPER FUNCTIONS ====================
def api_get(endpoint: str, params: dict = None) -> Optional[dict]:
    """Make GET request to API"""
    try:
        response = requests.get(f"{API_BASE}/{endpoint}", params=params, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None

def api_post(endpoint: str, data: dict = None) -> Optional[dict]:
    """Make POST request to API"""
    try:
        response = requests.post(f"{API_BASE}/{endpoint}", json=data, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None

def get_bias_label(score: float) -> tuple:
    """Get bias label and color based on score"""
    if score is None:
        return "Unknown", "bias-neutral"
    if score < -0.3:
        return "Left-Leaning", "bias-left"
    elif score > 0.3:
        return "Right-Leaning", "bias-right"
    else:
        return "Neutral", "bias-neutral"

def format_date(date_str: str) -> str:
    """Format datetime string"""
    if not date_str:
        return "Unknown"
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime("%b %d, %Y %I:%M %p")
    except:
        return date_str

# ==================== SIDEBAR ====================
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/news.png", width=80)
    st.title("🎛️ Controls")
    
    # Health Check
    st.subheader("System Status")
    if st.button("🔍 Check Health", use_container_width=True):
        health = api_get("health")
        if health and health.get("status") == "healthy":
            st.success("✅ System Healthy")
            st.info(f"🗄️ Database: {'Connected' if health.get('database') else 'Disconnected'}")
        else:
            st.error("❌ System Unhealthy")
    
    st.divider()
    
    # Filters
    st.subheader("📊 Filters")
    time_range = st.selectbox(
        "Time Range",
        options=[6, 12, 24, 48, 72, 168],
        format_func=lambda x: f"Last {x} hours",
        index=3
    )
    
    max_articles = st.slider("Max Articles", 10, 200, 50, 10)
    
    category_options = ["All", "politics", "business", "technology", "sports", "health", "science", "entertainment"]
    selected_category = st.selectbox("Category", category_options)
    
    st.divider()
    
    # Actions
    st.subheader("⚡ Actions")
    if st.button("🔄 Fetch New Articles", use_container_width=True):
        with st.spinner("Fetching articles..."):
            result = api_post("ingest")
            if result:
                st.success("✅ Ingestion started!")
                st.info("Refresh the page in a few moments to see new articles")

# ==================== MAIN CONTENT ====================

# Header
st.markdown("""
<div class="main-header">
    <h1>📰 News Bias Analyzer</h1>
    <p>Analyze news coverage across multiple sources and detect media bias</p>
</div>
""", unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📰 Latest News", "🔗 Story Clusters", "⚖️ Bias Comparison", "📊 Statistics"])

# ==================== TAB 1: LATEST NEWS ====================
with tab1:
    st.header("Latest News Articles")
    
    # Fetch articles
    params = {"limit": max_articles, "hours": time_range}
    if selected_category != "All":
        params["category"] = selected_category
    
    articles = api_get("articles", params=params)
    
    if not articles:
        st.warning("📭 No articles found. Try fetching new articles or adjusting filters.")
    else:
        st.success(f"📚 Found {len(articles)} articles")
        
        # Display articles
        for article in articles:
            title = article.get("title", "Untitled")
            source = article.get("source", "Unknown")
            category = article.get("category", "general")
            bias_score = article.get("bias_score")
            sentiment = article.get("sentiment")
            url = article.get("url", "#")
            published = article.get("published_at")
            summary = article.get("summary", "No summary available")
            
            bias_label, bias_class = get_bias_label(bias_score)
            
            # Article card
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    st.markdown(f"### [{title}]({url})")
                    st.markdown(f"""
                    <span class="category-badge cat-{category}">{category.upper()}</span>
                    <span style="color: #666; font-size: 0.9rem;">
                        📅 {format_date(published)} | 📰 {source}
                    </span>
                    """, unsafe_allow_html=True)
                    st.write(summary)
                
                with col2:
                    if bias_score is not None:
                        st.metric("Bias Score", f"{bias_score:.2f}")
                        st.markdown(f'<p class="{bias_class}">{bias_label}</p>', unsafe_allow_html=True)
                    
                    if sentiment is not None:
                        sentiment_emoji = "😊" if sentiment > 0.1 else "😐" if sentiment > -0.1 else "😞"
                        st.metric("Sentiment", f"{sentiment:.2f} {sentiment_emoji}")
                
                st.divider()

# ==================== TAB 2: STORY CLUSTERS ====================
with tab2:
    st.header("Story Clusters")
    st.write("Articles grouped by similar topics and events")
    
    clusters = api_get("clusters", params={"hours": time_range})
    
    if not clusters:
        st.warning("📭 No clusters found.")
    else:
        st.success(f"🔗 Found {len(clusters)} story clusters")
        
        for cluster in clusters[:20]:  # Show top 20 clusters
            cluster_id = cluster.get("cluster_id", "unknown")
            rep_title = cluster.get("representative_title", "Untitled Cluster")
            article_count = cluster.get("article_count", 0)
            articles_in_cluster = cluster.get("articles", [])
            
            with st.expander(f"📌 {rep_title} ({article_count} articles)"):
                st.write(f"**Cluster ID:** `{cluster_id}`")
                
                # Show articles in cluster
                for art in articles_in_cluster[:10]:
                    art_title = art.get("title", "Untitled")
                    art_source = art.get("source", "Unknown")
                    art_bias = art.get("bias_score")
                    art_url = art.get("url", "#")
                    
                    bias_label, bias_class = get_bias_label(art_bias)
                    
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.markdown(f"[{art_title}]({art_url})")
                    with col2:
                        st.write(f"📰 {art_source}")
                    with col3:
                        if art_bias is not None:
                            st.markdown(f'<span class="{bias_class}">{bias_label}</span>', unsafe_allow_html=True)

# ==================== TAB 3: BIAS COMPARISON ====================
with tab3:
    st.header("Bias Comparison")
    st.write("Compare how different outlets cover the same story")
    
    # Get clusters for selection
    clusters = api_get("clusters", params={"hours": time_range})
    
    if clusters:
        cluster_options = {f"{c.get('representative_title', 'Untitled')} ({c.get('article_count', 0)} articles)": c.get('cluster_id') 
                          for c in clusters[:20]}
        
        selected_cluster_name = st.selectbox("Select a story cluster:", list(cluster_options.keys()))
        
        if st.button("📊 Compare Coverage"):
            cluster_id = cluster_options[selected_cluster_name]
            comparison = api_get(f"compare/{cluster_id}")
            
            if comparison:
                st.subheader("Bias Distribution")
                
                articles = comparison.get("articles", [])
                if articles:
                    # Create DataFrame
                    df = pd.DataFrame(articles)
                    
                    # Display chart
                    if "bias_score" in df.columns and "source" in df.columns:
                        chart_data = df[["source", "bias_score"]].set_index("source")
                        st.bar_chart(chart_data)
                    
                    # Display table
                    st.subheader("Article Details")
                    display_cols = ["title", "source", "bias_score", "sentiment"]
                    available_cols = [col for col in display_cols if col in df.columns]
                    st.dataframe(df[available_cols], use_container_width=True)
                else:
                    st.info("No articles found in this cluster")
    else:
        st.warning("No clusters available for comparison")

# ==================== TAB 4: STATISTICS ====================
with tab4:
    st.header("Statistics & Insights")
    
    # Get category stats
    categories = api_get("categories")
    
    if categories:
        # Display as cards
        cols = st.columns(4)
        for idx, cat in enumerate(categories[:8]):
            with cols[idx % 4]:
                st.markdown(f"""
                <div class="stat-card">
                    <p class="stat-number">{cat.get('count', 0)}</p>
                    <p class="stat-label">{cat.get('name', 'Unknown').upper()}</p>
                </div>
                """, unsafe_allow_html=True)
        
        st.divider()
        
        # Detailed table
        st.subheader("Category Breakdown")
        df_stats = pd.DataFrame(categories)
        if not df_stats.empty:
            st.dataframe(df_stats, use_container_width=True, hide_index=True)
    else:
        st.warning("No statistics available")

# ==================== FOOTER ====================
st.divider()
st.caption(f"🔗 Connected to: {API_BASE} | ⏰ Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
