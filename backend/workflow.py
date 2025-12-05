"""
Prefect Workflow for Scheduled News Processing
Run: python workflow.py
"""

from prefect import flow, task
from prefect.schedules import IntervalSchedule
from datetime import timedelta
import asyncio

from ingestion import NewsIngester
from preprocessing import ArticlePreprocessor
from clustering import ArticleClusterer
from summarization import ArticleSummarizer
from bias_analyzer import BiasAnalyzer
from category_classifier import CategoryClassifier
from database import DatabaseManager

@task(name="Ingest Articles", retries=2, retry_delay_seconds=60)
def ingest_articles():
    """Task to fetch articles from all sources"""
    ingester = NewsIngester()
    articles = ingester.fetch_articles()
    print(f"✓ Ingested {len(articles)} articles")
    return articles

@task(name="Preprocess Articles", retries=1)
def preprocess_articles(raw_articles):
    """Task to clean and preprocess articles"""
    preprocessor = ArticlePreprocessor()
    processed = []
    
    for article in raw_articles:
        result = preprocessor.process(article)
        if result:
            processed.append(result)
    
    print(f"✓ Processed {len(processed)} articles")
    return processed

@task(name="Cluster Articles", retries=1)
def cluster_articles(articles):
    """Task to group similar articles"""
    clusterer = ArticleClusterer()
    clusters = clusterer.cluster_articles(articles)
    print(f"✓ Created {len(clusters)} clusters")
    return clusters

@task(name="Summarize and Analyze", retries=1)
def summarize_and_analyze(clusters):
    """Task to generate summaries, analyze bias, and classify categories"""
    summarizer = ArticleSummarizer()
    bias_analyzer = BiasAnalyzer()
    category_classifier = CategoryClassifier()
    
    analyzed_articles = []
    
    for cluster_id, articles in clusters.items():
        for article in articles:
            # Generate summary
            article['summary'] = summarizer.summarize(article['content'])
            
            # Analyze bias
            bias_results = bias_analyzer.analyze(article)
            article.update(bias_results)
            
            # Classify category
            article['category'] = category_classifier.classify(article)
            
            # Add cluster ID
            article['cluster_id'] = cluster_id
            
            analyzed_articles.append(article)
    
    print(f"✓ Analyzed {len(analyzed_articles)} articles")
    
    # Show category distribution
    from collections import Counter
    categories = [a['category'] for a in analyzed_articles]
    distribution = Counter(categories)
    print(f"Category distribution: {dict(distribution)}")
    
    return analyzed_articles

@task(name="Save to Database", retries=2)
def save_to_database(articles):
    """Task to persist articles to database"""
    db = DatabaseManager()
    
    saved_count = 0
    for article in articles:
        article_id = db.save_article(article)
        if article_id:
            saved_count += 1
    
    db.close()
    print(f"✓ Saved {saved_count} articles to database")
    return saved_count

@flow(name="News Processing Pipeline")
def news_processing_pipeline():
    """Main workflow for processing news articles"""
    print("\n" + "="*50)
    print("Starting News Processing Pipeline")
    print("="*50 + "\n")
    
    # Step 1: Ingest
    raw_articles = ingest_articles()
    
    if not raw_articles:
        print("No articles fetched. Exiting.")
        return
    
    # Step 2: Preprocess
    processed_articles = preprocess_articles(raw_articles)
    
    if not processed_articles:
        print("No articles after preprocessing. Exiting.")
        return
    
    # Step 3: Cluster
    clusters = cluster_articles(processed_articles)
    
    # Step 4: Summarize and Analyze
    analyzed_articles = summarize_and_analyze(clusters)
    
    # Step 5: Save
    saved_count = save_to_database(analyzed_articles)
    
    print("\n" + "="*50)
    print(f"Pipeline Complete: {saved_count} articles processed")
    print("="*50 + "\n")

# Create a scheduled deployment (runs every 6 hours)
@flow(name="Scheduled News Pipeline")
def scheduled_pipeline():
    """Scheduled version of the pipeline"""
    news_processing_pipeline()

if __name__ == "__main__":
    # Run immediately
    news_processing_pipeline()
    
    # To run on a schedule, use:
    # scheduled_pipeline.serve(
    #     name="news-pipeline-deployment",
    #     interval=timedelta(hours=6)
    # )