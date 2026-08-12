"""
News Processing Workflow
Run: python workflow.py
"""

from datetime import datetime
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.ingestion import NewsIngester
from backend.preprocessing import ArticlePreprocessor
from backend.clustering import ArticleClusterer
from backend.summarization import ArticleSummarizer
from backend.bias_analyzer import BiasAnalyzer
from backend.category_classifier import CategoryClassifier
from backend.database import DatabaseManager

def run_pipeline(categories=None):
    """Complete news processing pipeline"""
    print("\n" + "="*60)
    print("Starting News Processing Pipeline")
    print("="*60 + "\n")
    
    # Initialize components
    print("Initializing components...")
    ingester = NewsIngester()
    preprocessor = ArticlePreprocessor()
    clusterer = ArticleClusterer()
    summarizer = ArticleSummarizer()
    bias_analyzer = BiasAnalyzer()
    category_classifier = CategoryClassifier()
    db = DatabaseManager()
    
    # Step 1: Ingest
    print("\n[1/5] Ingesting articles...")
    raw_articles = ingester.fetch_articles(categories)
    print(f"✓ Ingested {len(raw_articles)} articles")
    
    if not raw_articles:
        print("No articles fetched. Exiting.")
        return
    
    # Step 2: Preprocess
    print("\n[2/5] Preprocessing articles...")
    processed_articles = []
    for article in raw_articles:
        processed = preprocessor.process(article)
        if processed:
            processed_articles.append(processed)
    print(f"✓ Processed {len(processed_articles)} articles")
    
    if not processed_articles:
        print("No articles after preprocessing. Exiting.")
        return
    
    # Step 3: Cluster
    print("\n[3/5] Clustering articles...")
    clusters = clusterer.cluster_articles(processed_articles)
    print(f"✓ Created {len(clusters)} clusters")
    
    # Step 4: Analyze
    print("\n[4/5] Analyzing and summarizing...")
    analyzed_count = 0
    for cluster_id, articles in clusters.items():
        for article in articles:
            article['summary'] = summarizer.summarize(article.get('content', ''))
            bias_results = bias_analyzer.analyze(article)
            article.update(bias_results)
            article['category'] = category_classifier.classify(article)
            article['cluster_id'] = cluster_id
            analyzed_count += 1
    print(f"✓ Analyzed {analyzed_count} articles")
    
    # Step 5: Save
    print("\n[5/5] Saving to database...")
    saved_count = 0
    for cluster_id, articles in clusters.items():
        for article in articles:
            article_id = db.save_article(article)
            if article_id:
                saved_count += 1
    print(f"✓ Saved {saved_count} articles to database")
    
    print("\n" + "="*60)
    print(f"Pipeline Complete: {saved_count} articles processed")
    print("="*60 + "\n")
    
    db.close()

if __name__ == "__main__":
    run_pipeline()