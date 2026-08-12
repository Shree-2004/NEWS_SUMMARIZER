"""
News Bias Analyzer - Main Application (safe, lazy init)
FastAPI backend for news aggregation, analysis, and bias detection

- Uses package-qualified imports (backend.*)
- Performs lazy initialization of heavy components to avoid import-time failures
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import uvicorn
from pydantic import BaseModel
import os
import asyncio
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

# NOTE: do NOT import heavy modules at top-level. Use package-qualified names inside ensure_components().
# This avoids import-time errors and lets uvicorn find `app` quickly.

app = FastAPI(title="News Bias Analyzer API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Components (lazy initialized)
db = None
ingester = None
preprocessor = None
clusterer = None
summarizer = None
bias_analyzer = None
category_classifier = None

# Scheduler for real-time updates
scheduler = BackgroundScheduler()
scheduler_running = False

def ensure_components():
    """
    Lazily import and initialize project components.
    Call this at the start of endpoints that require these objects.
    """
    global db, ingester, preprocessor, clusterer, summarizer, bias_analyzer, category_classifier

    if db is not None:
        return

    try:
        # package-qualified imports to ensure correct resolution
        from backend.database import DatabaseManager
        from backend.ingestion import NewsIngester
        from backend.preprocessing import ArticlePreprocessor
        from backend.clustering import ArticleClusterer
        from backend.summarization import ArticleSummarizer
        from backend.bias_analyzer import BiasAnalyzer
        from backend.category_classifier import CategoryClassifier
    except Exception as e:
        # Re-raise with context so import-time failures show up in tracebacks
        raise RuntimeError(f"Failed to import backend components: {e}") from e

    # instantiate - these may perform heavier work (model load, DB connect)
    db = DatabaseManager()
    ingester = NewsIngester()
    preprocessor = ArticlePreprocessor()
    clusterer = ArticleClusterer()
    summarizer = ArticleSummarizer()
    bias_analyzer = BiasAnalyzer()
    category_classifier = CategoryClassifier()


# Pydantic models (kept light-weight)
class Article(BaseModel):
    id: Optional[int] = None
    title: str
    source: str
    url: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    published_at: Optional[datetime] = None
    category: Optional[str] = None
    bias_score: Optional[float] = None
    sentiment: Optional[float] = None
    subjectivity: Optional[float] = None
    cluster_id: Optional[str] = None

class Cluster(BaseModel):
    cluster_id: str
    articles: List[Article]
    representative_title: str
    article_count: int

class BiasComparison(BaseModel):
    cluster_id: str
    articles: List[Article]
    bias_distribution: Dict[str, Any]


@app.get("/")
async def root():
    return {
        "message": "News Bias Analyzer API",
        "version": "1.0.0",
        "endpoints": {
            "articles": "/articles",
            "clusters": "/clusters",
            "ingest": "/ingest",
            "compare": "/compare/{cluster_id}",
            "health": "/health"
        }
    }


@app.get("/articles", response_model=List[Article])
async def get_articles(
    limit: int = Query(50, ge=1, le=200),
    source: Optional[str] = None,
    category: Optional[str] = None,
    hours: int = Query(24, ge=1, le=168)
):
    """Get recent articles with optional filtering"""
    ensure_components()
    since = datetime.utcnow() - timedelta(hours=hours)
    articles = db.get_articles(limit=limit, source=source, category=category, since=since)
    return articles


@app.get("/clusters", response_model=List[Cluster])
async def get_clusters(
    category: Optional[str] = None,
    hours: int = Query(24, ge=1, le=168)
):
    """Get article clusters representing the same story"""
    ensure_components()
    since = datetime.utcnow() - timedelta(hours=hours)
    clusters = db.get_clusters(since=since, category=category)
    return clusters


@app.get("/compare/{cluster_id}", response_model=BiasComparison)
async def compare_coverage(cluster_id: str):
    """Compare how different outlets cover the same story"""
    ensure_components()
    comparison = db.get_bias_comparison(cluster_id)
    if not comparison:
        raise HTTPException(status_code=404, detail="Cluster not found")
    return comparison


@app.get("/categories")
async def get_categories():
    """Get available news categories with article counts"""
    ensure_components()
    categories = [
        'politics', 'business', 'technology', 'sports',
        'health', 'science', 'entertainment', 'general'
    ]

    result = []
    for category in categories:
        count = db.get_article_count_by_category(category)
        result.append({
            'id': category,
            'name': category.capitalize(),
            'count': count
        })

    return result


@app.post("/ingest")
async def trigger_ingestion(
    background_tasks: BackgroundTasks,
    categories: Optional[List[str]] = None
):
    """Trigger news ingestion and processing pipeline for specific categories"""
    # don't fully initialize heavy components here if you don't want immediate cost,
    # but run_pipeline will call ensure_components() anyway.
    background_tasks.add_task(run_pipeline, categories)
    return {
        "message": "Ingestion pipeline started",
        "status": "processing",
        "categories": categories or "all"
    }


async def run_pipeline(categories: Optional[List[str]] = None):
    """Complete news processing pipeline (runs in background task)"""
    ensure_components()
    print("Starting ingestion pipeline...")
    if categories:
        print(f"Focusing on categories: {categories}")

    # Step 1: Ingest articles
    raw_articles = ingester.fetch_articles(categories)
    print(f"Ingested {len(raw_articles)} articles")

    # Step 2: Preprocess
    processed_articles = []
    for article in raw_articles:
        processed = preprocessor.process(article)
        if processed:
            processed_articles.append(processed)
    print(f"Processed {len(processed_articles)} articles")

    # Step 3: Deduplicate and cluster
    clusters = clusterer.cluster_articles(processed_articles)
    print(f"Created {len(clusters)} clusters")

    # Step 4: Summarize, analyze, and classify
    for cluster_id, articles in clusters.items():
        for article in articles:
            # be defensive: content may be None
            content = article.get('content') or ""
            article['summary'] = summarizer.summarize(content)
            bias_results = bias_analyzer.analyze(article)
            # merge bias_results into article (safe update)
            if isinstance(bias_results, dict):
                article.update(bias_results)
            article['category'] = category_classifier.classify(article)
            article['cluster_id'] = cluster_id

            # Store in database
            db.save_article(article)

    print("Pipeline completed successfully")


@app.get("/health")
async def health_check():
    try:
        ensure_components()
        db_ok = db.check_connection()
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "database": db_ok
    }


@app.on_event("startup")
async def startup_event():
    """Start background scheduler on application startup"""
    global scheduler_running
    
    enable_scheduler = os.getenv("ENABLE_SCHEDULER", "false").lower() == "true"
    
    if enable_scheduler:
        interval_hours = int(os.getenv("FETCH_INTERVAL_HOURS", "6"))
        
        # Add job to scheduler
        scheduler.add_job(
            func=scheduled_news_fetch,
            trigger=IntervalTrigger(hours=interval_hours),
            id='news_fetch_job',
            name='Automatic News Fetching',
            replace_existing=True
        )
        
        scheduler.start()
        scheduler_running = True
        print(f"✅ Real-time scheduler started: Fetching news every {interval_hours} hours")
    else:
        print("ℹ️  Scheduler disabled. Set ENABLE_SCHEDULER=true to enable automatic fetching.")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global scheduler_running
    if scheduler_running:
        scheduler.shutdown()
        scheduler_running = False
        print("🛑 Scheduler stopped")


def scheduled_news_fetch():
    """Background job to fetch news periodically"""
    print(f"\n{'='*60}")
    print(f"🔄 Scheduled News Fetch - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    try:
        # Run the pipeline synchronously in the background thread
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(run_pipeline())
        loop.close()
        
        print(f"\n✅ Scheduled fetch completed successfully")
    except Exception as e:
        print(f"\n❌ Scheduled fetch failed: {str(e)}")


@app.get("/scheduler/status")
async def get_scheduler_status():
    """Get current scheduler status and next run time"""
    if not scheduler_running:
        return {
            "enabled": False,
            "message": "Scheduler is disabled. Set ENABLE_SCHEDULER=true to enable."
        }
    
    jobs = scheduler.get_jobs()
    job_info = []
    
    for job in jobs:
        job_info.append({
            "id": job.id,
            "name": job.name,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None
        })
    
    return {
        "enabled": True,
        "running": scheduler.running,
        "jobs": job_info,
        "interval_hours": int(os.getenv("FETCH_INTERVAL_HOURS", "6"))
    }


if __name__ == "__main__":
    # run with uvicorn when executed directly
    uvicorn.run(app, host="127.0.0.1", port=8000)
