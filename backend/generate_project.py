"""
News Bias Analyzer - Main Application
FastAPI backend for news aggregation, analysis, and bias detection
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime, timedelta
import uvicorn
from pydantic import BaseModel

from ingestion import NewsIngester
from preprocessing import ArticlePreprocessor
from clustering import ArticleClusterer
from summarization import ArticleSummarizer
from bias_analyzer import BiasAnalyzer
from database import DatabaseManager

app = FastAPI(title="News Bias Analyzer API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
db = DatabaseManager()
ingester = NewsIngester()
preprocessor = ArticlePreprocessor()
clusterer = ArticleClusterer()
summarizer = ArticleSummarizer()
bias_analyzer = BiasAnalyzer()

# Pydantic models
class Article(BaseModel):
    id: int
    title: str
    source: str
    url: str
    content: Optional[str]
    summary: Optional[str]
    published_at: datetime
    category: Optional[str]
    bias_score: Optional[float]
    sentiment: Optional[float]
    subjectivity: Optional[float]
    cluster_id: Optional[str]

class Cluster(BaseModel):
    cluster_id: str
    articles: List[Article]
    representative_title: str
    article_count: int

class BiasComparison(BaseModel):
    cluster_id: str
    articles: List[Article]
    bias_distribution: dict

@app.get("/")
async def root():
    return {
        "message": "News Bias Analyzer API",
        "version": "1.0.0",
        "endpoints": {
            "articles": "/articles",
            "clusters": "/clusters",
            "ingest": "/ingest",
            "compare": "/compare/{cluster_id}"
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
    since = datetime.utcnow() - timedelta(hours=hours)
    articles = db.get_articles(limit=limit, source=source, category=category, since=since)
    return articles

@app.get("/clusters", response_model=List[Cluster])
async def get_clusters(
    category: Optional[str] = None,
    hours: int = Query(24, ge=1, le=168)
):
    """Get article clusters representing the same story"""
    since = datetime.utcnow() - timedelta(hours=hours)
    clusters = db.get_clusters(since=since, category=category)
    return clusters

@app.get("/compare/{cluster_id}", response_model=BiasComparison)
async def compare_coverage(cluster_id: str):
    """Compare how different outlets cover the same story"""
    comparison = db.get_bias_comparison(cluster_id)
    if not comparison:
        raise HTTPException(status_code=404, detail="Cluster not found")
    return comparison

@app.post("/ingest")
async def trigger_ingestion(background_tasks: BackgroundTasks):
    """Trigger news ingestion and processing pipeline"""
    background_tasks.add_task(run_pipeline)
    return {"message": "Ingestion pipeline started", "status": "processing"}

async def run_pipeline():
    """Complete news processing pipeline"""
    print("Starting ingestion pipeline...")
    
    # Step 1: Ingest articles
    raw_articles = ingester.fetch_articles()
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
    
    # Step 4: Summarize and analyze
    for cluster_id, articles in clusters.items():
        for article in articles:
            article['summary'] = summarizer.summarize(article['content'])
            bias_results = bias_analyzer.analyze(article)
            article.update(bias_results)
            article['cluster_id'] = cluster_id
            
            # Store in database
            db.save_article(article)
    
    print("Pipeline completed successfully")

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "database": db.check_connection()
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)