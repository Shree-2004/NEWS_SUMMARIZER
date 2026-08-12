"""
Simple script to test if the backend can save articles to PostgreSQL
without loading heavy AI models.
"""

from backend.database import DatabaseManager
from datetime import datetime

print("Testing PostgreSQL article save...")
print()

# Create database manager
db = DatabaseManager()

# Create a test article
test_article = {
    'title': 'Test Article - PostgreSQL Integration',
    'source': 'Test Source',
    'url': f'https://test.com/article-{datetime.now().timestamp()}',
    'content': 'This is a test article to verify PostgreSQL is working.',
    'summary': 'Test summary',
    'published_at': datetime.utcnow(),
    'language': 'en',
    'word_count': 10,
    'cluster_id': 'test_cluster_1',
    'category': 'technology',
    'bias_score': 0.0,
    'sentiment': 0.5,
    'subjectivity': 0.3,
    'emotional_language': 0.2,
    'hedging_language': 0.1,
    'lexical_diversity': 0.75,
    'source_citations': 1,
    'has_quotes': True
}

print("Saving test article to database...")
article_id = db.save_article(test_article)

if article_id:
    print(f"SUCCESS! Article saved with ID: {article_id}")
    print()
    
    # Retrieve it back
    print("Retrieving articles from database...")
    articles = db.get_articles(limit=5)
    print(f"Found {len(articles)} articles in database")
    
    if articles:
        print()
        print("Recent articles:")
        for art in articles:
            print(f"  - ID {art['id']}: {art['title']} ({art['source']})")
else:
    print("FAILED to save article")

db.close()
print()
print("Test complete!")
