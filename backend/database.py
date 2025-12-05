"""
Database Management Module
Handles PostgreSQL storage, vector embeddings, and data retrieval
"""

import psycopg2
from psycopg2.extras import RealDictCursor, execute_values
from typing import List, Dict, Optional
from datetime import datetime
import json
import numpy as np

class DatabaseManager:
    def __init__(self, connection_string: str = None):
        """
        Initialize database connection
        Default uses local PostgreSQL
        """
        if connection_string is None:
            connection_string = "postgresql://postgres:password@localhost:5432/news_bias_db"
        
        self.connection_string = connection_string
        self.conn = None
        self.connect()
        self.init_schema()
    
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(self.connection_string)
            print("Database connection established")
        except Exception as e:
            print(f"Error connecting to database: {e}")
            self.conn = None
    
    def init_schema(self):
        """Initialize database schema"""
        if not self.conn:
            return
        
        schema_sql = """
        CREATE TABLE IF NOT EXISTS articles (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            source VARCHAR(255) NOT NULL,
            url TEXT UNIQUE NOT NULL,
            content TEXT,
            summary TEXT,
            published_at TIMESTAMP NOT NULL,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            language VARCHAR(10),
            word_count INTEGER,
            cluster_id VARCHAR(100),
            category VARCHAR(50),
            
            -- Bias analysis fields
            bias_score FLOAT,
            sentiment FLOAT,
            subjectivity FLOAT,
            emotional_language FLOAT,
            hedging_language FLOAT,
            lexical_diversity FLOAT,
            source_citations INTEGER,
            has_quotes BOOLEAN,
            
            -- Indexing
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_articles_published ON articles(published_at DESC);
        CREATE INDEX IF NOT EXISTS idx_articles_cluster ON articles(cluster_id);
        CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source);
        CREATE INDEX IF NOT EXISTS idx_articles_bias ON articles(bias_score);
        CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category);
        
        -- Table for storing embeddings (for vector similarity search)
        CREATE TABLE IF NOT EXISTS article_embeddings (
            article_id INTEGER PRIMARY KEY REFERENCES articles(id) ON DELETE CASCADE,
            embedding_vector FLOAT[] NOT NULL,
            model_version VARCHAR(50) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_embeddings_article ON article_embeddings(article_id);
        """
        
        try:
            with self.conn.cursor() as cur:
                cur.execute(schema_sql)
            self.conn.commit()
            print("Database schema initialized")
        except Exception as e:
            print(f"Error initializing schema: {e}")
            self.conn.rollback()
    
    def save_article(self, article: Dict) -> Optional[int]:
        """Save or update an article"""
        if not self.conn:
            return None
        
        sql = """
        INSERT INTO articles (
            title, source, url, content, summary, published_at,
            language, word_count, cluster_id, category,
            bias_score, sentiment, subjectivity,
            emotional_language, hedging_language, lexical_diversity,
            source_citations, has_quotes
        ) VALUES (
            %(title)s, %(source)s, %(url)s, %(content)s, %(summary)s, %(published_at)s,
            %(language)s, %(word_count)s, %(cluster_id)s, %(category)s,
            %(bias_score)s, %(sentiment)s, %(subjectivity)s,
            %(emotional_language)s, %(hedging_language)s, %(lexical_diversity)s,
            %(source_citations)s, %(has_quotes)s
        )
        ON CONFLICT (url) DO UPDATE SET
            summary = EXCLUDED.summary,
            cluster_id = EXCLUDED.cluster_id,
            category = EXCLUDED.category,
            bias_score = EXCLUDED.bias_score,
            sentiment = EXCLUDED.sentiment,
            subjectivity = EXCLUDED.subjectivity,
            updated_at = CURRENT_TIMESTAMP
        RETURNING id;
        """
        
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, article)
                article_id = cur.fetchone()[0]
            self.conn.commit()
            return article_id
        except Exception as e:
            print(f"Error saving article: {e}")
            self.conn.rollback()
            return None
    
    def save_embedding(self, article_id: int, embedding: np.ndarray, model_version: str = "v1"):
        """Save article embedding for similarity search"""
        if not self.conn:
            return
        
        sql = """
        INSERT INTO article_embeddings (article_id, embedding_vector, model_version)
        VALUES (%s, %s, %s)
        ON CONFLICT (article_id) DO UPDATE SET
            embedding_vector = EXCLUDED.embedding_vector,
            model_version = EXCLUDED.model_version,
            created_at = CURRENT_TIMESTAMP;
        """
        
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, (article_id, embedding.tolist(), model_version))
            self.conn.commit()
        except Exception as e:
            print(f"Error saving embedding: {e}")
            self.conn.rollback()
    
    def get_articles(
        self,
        limit: int = 50,
        source: Optional[str] = None,
        category: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[Dict]:
        """Retrieve articles with optional filtering"""
        if not self.conn:
            return []
        
        sql = "SELECT * FROM articles WHERE 1=1"
        params = []
        
        if source:
            sql += " AND source = %s"
            params.append(source)
        
        if category:
            sql += " AND category = %s"
            params.append(category)
        
        if since:
            sql += " AND published_at >= %s"
            params.append(since)
        
        sql += " ORDER BY published_at DESC LIMIT %s"
        params.append(limit)
        
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql, params)
                return [dict(row) for row in cur.fetchall()]
        except Exception as e:
            print(f"Error fetching articles: {e}")
            return []
    
    def get_clusters(self, since: Optional[datetime] = None, category: Optional[str] = None) -> List[Dict]:
        """Get article clusters"""
        if not self.conn:
            return []
        
        sql = """
        SELECT 
            cluster_id,
            COUNT(*) as article_count,
            MIN(title) as representative_title,
            json_agg(
                json_build_object(
                    'id', id,
                    'title', title,
                    'source', source,
                    'url', url,
                    'summary', summary,
                    'published_at', published_at,
                    'category', category,
                    'bias_score', bias_score,
                    'sentiment', sentiment,
                    'subjectivity', subjectivity
                )
            ) as articles
        FROM articles
        WHERE cluster_id IS NOT NULL
        """
        
        params = []
        
        if since:
            sql += " AND published_at >= %s"
            params.append(since)
        
        if category:
            sql += " AND category = %s"
            params.append(category)
        
        sql += " GROUP BY cluster_id HAVING COUNT(*) > 1 ORDER BY MAX(published_at) DESC"
        
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql, params)
                return [dict(row) for row in cur.fetchall()]
        except Exception as e:
            print(f"Error fetching clusters: {e}")
            return []
    
    def get_bias_comparison(self, cluster_id: str) -> Optional[Dict]:
        """Get bias comparison for articles in a cluster"""
        if not self.conn:
            return None
        
        sql = """
        SELECT 
            cluster_id,
            json_agg(
                json_build_object(
                    'id', id,
                    'title', title,
                    'source', source,
                    'url', url,
                    'summary', summary,
                    'published_at', published_at,
                    'bias_score', bias_score,
                    'sentiment', sentiment,
                    'subjectivity', subjectivity
                )
            ) as articles,
            AVG(bias_score) as avg_bias,
            STDDEV(bias_score) as bias_std,
            MIN(bias_score) as most_left,
            MAX(bias_score) as most_right
        FROM articles
        WHERE cluster_id = %s
        GROUP BY cluster_id;
        """
        
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql, [cluster_id])
                result = cur.fetchone()
                if result:
                    return dict(result)
                return None
        except Exception as e:
            print(f"Error fetching bias comparison: {e}")
            return None
    
    def get_article_count_by_category(self, category: str) -> int:
        """Get count of articles in a specific category"""
        if not self.conn:
            return 0
        
        sql = "SELECT COUNT(*) FROM articles WHERE category = %s"
        
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, [category])
                return cur.fetchone()[0]
        except Exception as e:
            print(f"Error getting category count: {e}")
            return 0
    
    def get_category_stats(self) -> Dict[str, int]:
        """Get article counts for all categories"""
        if not self.conn:
            return {}
        
        sql = """
        SELECT category, COUNT(*) as count 
        FROM articles 
        WHERE category IS NOT NULL 
        GROUP BY category
        """
        
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql)
                return {row['category']: row['count'] for row in cur.fetchall()}
        except Exception as e:
            print(f"Error getting category stats: {e}")
            return {}
    
    def check_connection(self) -> bool:
        """Check if database connection is alive"""
        if not self.conn:
            return False
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT 1")
            return True
        except:
            return False
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("Database connection closed")

# Test function
if __name__ == "__main__":
    db = DatabaseManager()
    
    # Test article
    sample_article = {
        'title': 'Test Article',
        'source': 'Test Source',
        'url': 'https://example.com/test-' + str(datetime.now().timestamp()),
        'content': 'This is test content.',
        'summary': 'Test summary.',
        'published_at': datetime.utcnow(),
        'language': 'en',
        'word_count': 4,
        'cluster_id': 'test_cluster',
        'bias_score': 0.1,
        'sentiment': 0.5,
        'subjectivity': 0.3,
        'emotional_language': 0.2,
        'hedging_language': 0.4,
        'lexical_diversity': 0.75,
        'source_citations': 2,
        'has_quotes': True
    }
    
    article_id = db.save_article(sample_article)
    print(f"Saved article with ID: {article_id}")
    
    articles = db.get_articles(limit=5)
    print(f"Retrieved {len(articles)} articles")
    
    db.close()