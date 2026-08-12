# """
# Prefect Workflow for Scheduled News Processing
# Run: python workflow.py
# """

# from prefect import flow, task
# import asyncio

# from ingestion import NewsIngester
# from preprocessing import ArticlePreprocessor
# from clustering import ArticleClusterer
# from summarization import ArticleSummarizer
# from bias_analyzer import BiasAnalyzer
# from category_classifier import CategoryClassifier
# from database import DatabaseManager

# @task(name="Ingest Articles", retries=2, retry_delay_seconds=60)
# def ingest_articles():
#     """Task to fetch articles from all sources"""
#     ingester = NewsIngester()
#     articles = ingester.fetch_articles()
#     print(f"✓ Ingested {len(articles)} articles")
#     return articles

# @task(name="Preprocess Articles", retries=1)
# def preprocess_articles(raw_articles):
#     """Task to clean and preprocess articles"""
#     preprocessor = ArticlePreprocessor()
#     processed = []
    
#     for article in raw_articles:
#         result = preprocessor.process(article)
#         if result:
#             processed.append(result)
    
#     print(f"✓ Processed {len(processed)} articles")
#     return processed

# @task(name="Cluster Articles", retries=1)
# def cluster_articles(articles):
#     """Task to group similar articles"""
#     clusterer = ArticleClusterer()
#     clusters = clusterer.cluster_articles(articles)
#     print(f"✓ Created {len(clusters)} clusters")
#     return clusters

# @task(name="Summarize and Analyze", retries=1)
# def summarize_and_analyze(clusters):
#     """Task to generate summaries, analyze bias, and classify categories"""
#     summarizer = ArticleSummarizer()
#     bias_analyzer = BiasAnalyzer()
#     category_classifier = CategoryClassifier()
    
#     analyzed_articles = []
    
#     for cluster_id, articles in clusters.items():
#         for article in articles:
#             # Generate summary
#             article['summary'] = summarizer.summarize(article['content'])
            
#             # Analyze bias
#             bias_results = bias_analyzer.analyze(article)
#             article.update(bias_results)
            
#             # Classify category
#             article['category'] = category_classifier.classify(article)
            
#             # Add cluster ID
#             article['cluster_id'] = cluster_id
            
#             analyzed_articles.append(article)
    
#     print(f"✓ Analyzed {len(analyzed_articles)} articles")
    
#     # Show category distribution
#     from collections import Counter
#     categories = [a['category'] for a in analyzed_articles]
#     distribution = Counter(categories)
#     print(f"Category distribution: {dict(distribution)}")
    
#     return analyzed_articles

# @task(name="Save to Database", retries=2)
# def save_to_database(articles):
#     """Task to persist articles to database"""
#     db = DatabaseManager()
    
#     saved_count = 0
#     for article in articles:
#         article_id = db.save_article(article)
#         if article_id:
#             saved_count += 1
    
#     db.close()
#     print(f"✓ Saved {saved_count} articles to database")
#     return saved_count

# @flow(name="News Processing Pipeline")
# def news_processing_pipeline():
#     """Main workflow for processing news articles"""
#     print("\n" + "="*50)
#     print("Starting News Processing Pipeline")
#     print("="*50 + "\n")
    
#     # Step 1: Ingest
#     raw_articles = ingest_articles()
    
#     if not raw_articles:
#         print("No articles fetched. Exiting.")
#         return
    
#     # Step 2: Preprocess
#     processed_articles = preprocess_articles(raw_articles)
    
#     if not processed_articles:
#         print("No articles after preprocessing. Exiting.")
#         return
    
#     # Step 3: Cluster
#     clusters = cluster_articles(processed_articles)
    
#     # Step 4: Summarize and Analyze
#     analyzed_articles = summarize_and_analyze(clusters)
    
#     # Step 5: Save
#     saved_count = save_to_database(analyzed_articles)
    
#     print("\n" + "="*50)
#     print(f"Pipeline Complete: {saved_count} articles processed")
#     print("="*50 + "\n")

# # Create a scheduled deployment (runs every 6 hours)
# @flow(name="Scheduled News Pipeline")
# def scheduled_pipeline():
#     """Scheduled version of the pipeline"""
#     news_processing_pipeline()

# if __name__ == "__main__":
#     # Run immediately
#     news_processing_pipeline()
    
#     # To run on a schedule, use:
#     # scheduled_pipeline.serve(
#     #     name="news-pipeline-deployment",
#     #     interval=timedelta(hours=6)
#     # )


# # """
# # News Processing Workflow
# # Run: python workflow.py
# # """

# # from datetime import datetime
# # import sys
# # import os

# # # Add backend to path
# # sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# # from backend.ingestion import NewsIngester
# # from backend.preprocessing import ArticlePreprocessor
# # from backend.clustering import ArticleClusterer
# # from backend.summarization import ArticleSummarizer
# # from backend.bias_analyzer import BiasAnalyzer
# # from backend.category_classifier import CategoryClassifier
# # from backend.database import DatabaseManager

# # def run_pipeline(categories=None):
# #     """Complete news processing pipeline"""
# #     print("\n" + "="*60)
# #     print("Starting News Processing Pipeline")
# #     print("="*60 + "\n")
    
# #     # Initialize components
# #     print("Initializing components...")
# #     ingester = NewsIngester()
# #     preprocessor = ArticlePreprocessor()
# #     clusterer = ArticleClusterer()
# #     summarizer = ArticleSummarizer()
# #     bias_analyzer = BiasAnalyzer()
# #     category_classifier = CategoryClassifier()
# #     db = DatabaseManager()
    
# #     # Step 1: Ingest
# #     print("\n[1/5] Ingesting articles...")
# #     raw_articles = ingester.fetch_articles(categories)
# #     print(f"✓ Ingested {len(raw_articles)} articles")
    
# #     if not raw_articles:
# #         print("No articles fetched. Exiting.")
# #         return
    
# #     # Step 2: Preprocess
# #     print("\n[2/5] Preprocessing articles...")
# #     processed_articles = []
# #     for article in raw_articles:
# #         processed = preprocessor.process(article)
# #         if processed:
# #             processed_articles.append(processed)
# #     print(f"✓ Processed {len(processed_articles)} articles")
    
# #     if not processed_articles:
# #         print("No articles after preprocessing. Exiting.")
# #         return
    
# #     # Step 3: Cluster
# #     print("\n[3/5] Clustering articles...")
# #     clusters = clusterer.cluster_articles(processed_articles)
# #     print(f"✓ Created {len(clusters)} clusters")
    
# #     # Step 4: Analyze
# #     print("\n[4/5] Analyzing and summarizing...")
# #     analyzed_count = 0
# #     for cluster_id, articles in clusters.items():
# #         for article in articles:
# #             article['summary'] = summarizer.summarize(article.get('content', ''))
# #             bias_results = bias_analyzer.analyze(article)
# #             article.update(bias_results)
# #             article['category'] = category_classifier.classify(article)
# #             article['cluster_id'] = cluster_id
# #             analyzed_count += 1
# #     print(f"✓ Analyzed {analyzed_count} articles")
    
# #     # Step 5: Save
# #     print("\n[5/5] Saving to database...")
# #     saved_count = 0
# #     for cluster_id, articles in clusters.items():
# #         for article in articles:
# #             article_id = db.save_article(article)
# #             if article_id:
# #                 saved_count += 1
# #     print(f"✓ Saved {saved_count} articles to database")
    
# #     print("\n" + "="*60)
# #     print(f"Pipeline Complete: {saved_count} articles processed")
# #     print("="*60 + "\n")
    
# #     db.close()

# # if __name__ == "__main__":
# #     run_pipeline()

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