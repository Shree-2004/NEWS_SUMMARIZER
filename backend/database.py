# """
# Database Management Module
# Handles PostgreSQL storage, vector embeddings, and data retrieval
# """

# import psycopg2
# from psycopg2.extras import RealDictCursor, execute_values
# from typing import List, Dict, Optional
# from datetime import datetime
# import json
# import numpy as np

# class DatabaseManager:
#     def __init__(self, connection_string: str = None):
#         """
#         Initialize database connection
#         Default uses local PostgreSQL
#         """
#         if connection_string is None:
#             connection_string = "postgresql://postgres:password@localhost:5432/news_bias_db"
        
#         self.connection_string = connection_string
#         self.conn = None
#         self.connect()
#         self.init_schema()
    
#     def connect(self):
#         """Establish database connection"""
#         try:
#             self.conn = psycopg2.connect(self.connection_string)
#             print("Database connection established")
#         except Exception as e:
#             print(f"Error connecting to database: {e}")
#             self.conn = None
    
#     def init_schema(self):
#         """Initialize database schema"""
#         if not self.conn:
#             return
        
#         schema_sql = """
#         CREATE TABLE IF NOT EXISTS articles (
#             id SERIAL PRIMARY KEY,
#             title TEXT NOT NULL,
#             source VARCHAR(255) NOT NULL,
#             url TEXT UNIQUE NOT NULL,
#             content TEXT,
#             summary TEXT,
#             published_at TIMESTAMP NOT NULL,
#             processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#             language VARCHAR(10),
#             word_count INTEGER,
#             cluster_id VARCHAR(100),
#             category VARCHAR(50),
            
#             -- Bias analysis fields
#             bias_score FLOAT,
#             sentiment FLOAT,
#             subjectivity FLOAT,
#             emotional_language FLOAT,
#             hedging_language FLOAT,
#             lexical_diversity FLOAT,
#             source_citations INTEGER,
#             has_quotes BOOLEAN,
            
#             -- Indexing
#             created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#             updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#         );
        
#         CREATE INDEX IF NOT EXISTS idx_articles_published ON articles(published_at DESC);
#         CREATE INDEX IF NOT EXISTS idx_articles_cluster ON articles(cluster_id);
#         CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source);
#         CREATE INDEX IF NOT EXISTS idx_articles_bias ON articles(bias_score);
#         CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category);
        
#         -- Table for storing embeddings (for vector similarity search)
#         CREATE TABLE IF NOT EXISTS article_embeddings (
#             article_id INTEGER PRIMARY KEY REFERENCES articles(id) ON DELETE CASCADE,
#             embedding_vector FLOAT[] NOT NULL,
#             model_version VARCHAR(50) NOT NULL,
#             created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#         );
        
#         CREATE INDEX IF NOT EXISTS idx_embeddings_article ON article_embeddings(article_id);
#         """
        
#         try:
#             with self.conn.cursor() as cur:
#                 cur.execute(schema_sql)
#             self.conn.commit()
#             print("Database schema initialized")
#         except Exception as e:
#             print(f"Error initializing schema: {e}")
#             self.conn.rollback()
    
#     def save_article(self, article: Dict) -> Optional[int]:
#         """Save or update an article"""
#         if not self.conn:
#             return None
        
#         sql = """
#         INSERT INTO articles (
#             title, source, url, content, summary, published_at,
#             language, word_count, cluster_id, category,
#             bias_score, sentiment, subjectivity,
#             emotional_language, hedging_language, lexical_diversity,
#             source_citations, has_quotes
#         ) VALUES (
#             %(title)s, %(source)s, %(url)s, %(content)s, %(summary)s, %(published_at)s,
#             %(language)s, %(word_count)s, %(cluster_id)s, %(category)s,
#             %(bias_score)s, %(sentiment)s, %(subjectivity)s,
#             %(emotional_language)s, %(hedging_language)s, %(lexical_diversity)s,
#             %(source_citations)s, %(has_quotes)s
#         )
#         ON CONFLICT (url) DO UPDATE SET
#             summary = EXCLUDED.summary,
#             cluster_id = EXCLUDED.cluster_id,
#             category = EXCLUDED.category,
#             bias_score = EXCLUDED.bias_score,
#             sentiment = EXCLUDED.sentiment,
#             subjectivity = EXCLUDED.subjectivity,
#             updated_at = CURRENT_TIMESTAMP
#         RETURNING id;
#         """
        
#         try:
#             with self.conn.cursor() as cur:
#                 cur.execute(sql, article)
#                 article_id = cur.fetchone()[0]
#             self.conn.commit()
#             return article_id
#         except Exception as e:
#             print(f"Error saving article: {e}")
#             self.conn.rollback()
#             return None
    
#     def save_embedding(self, article_id: int, embedding: np.ndarray, model_version: str = "v1"):
#         """Save article embedding for similarity search"""
#         if not self.conn:
#             return
        
#         sql = """
#         INSERT INTO article_embeddings (article_id, embedding_vector, model_version)
#         VALUES (%s, %s, %s)
#         ON CONFLICT (article_id) DO UPDATE SET
#             embedding_vector = EXCLUDED.embedding_vector,
#             model_version = EXCLUDED.model_version,
#             created_at = CURRENT_TIMESTAMP;
#         """
        
#         try:
#             with self.conn.cursor() as cur:
#                 cur.execute(sql, (article_id, embedding.tolist(), model_version))
#             self.conn.commit()
#         except Exception as e:
#             print(f"Error saving embedding: {e}")
#             self.conn.rollback()
    
#     def get_articles(
#         self,
#         limit: int = 50,
#         source: Optional[str] = None,
#         category: Optional[str] = None,
#         since: Optional[datetime] = None
#     ) -> List[Dict]:
#         """Retrieve articles with optional filtering"""
#         if not self.conn:
#             return []
        
#         sql = "SELECT * FROM articles WHERE 1=1"
#         params = []
        
#         if source:
#             sql += " AND source = %s"
#             params.append(source)
        
#         if category:
#             sql += " AND category = %s"
#             params.append(category)
        
#         if since:
#             sql += " AND published_at >= %s"
#             params.append(since)
        
#         sql += " ORDER BY published_at DESC LIMIT %s"
#         params.append(limit)
        
#         try:
#             with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
#                 cur.execute(sql, params)
#                 return [dict(row) for row in cur.fetchall()]
#         except Exception as e:
#             print(f"Error fetching articles: {e}")
#             return []
    
#     def get_clusters(self, since: Optional[datetime] = None, category: Optional[str] = None) -> List[Dict]:
#         """Get article clusters"""
#         if not self.conn:
#             return []
        
#         sql = """
#         SELECT 
#             cluster_id,
#             COUNT(*) as article_count,
#             MIN(title) as representative_title,
#             json_agg(
#                 json_build_object(
#                     'id', id,
#                     'title', title,
#                     'source', source,
#                     'url', url,
#                     'summary', summary,
#                     'published_at', published_at,
#                     'category', category,
#                     'bias_score', bias_score,
#                     'sentiment', sentiment,
#                     'subjectivity', subjectivity
#                 )
#             ) as articles
#         FROM articles
#         WHERE cluster_id IS NOT NULL
#         """
        
#         params = []
        
#         if since:
#             sql += " AND published_at >= %s"
#             params.append(since)
        
#         if category:
#             sql += " AND category = %s"
#             params.append(category)
        
#         sql += " GROUP BY cluster_id HAVING COUNT(*) > 1 ORDER BY MAX(published_at) DESC"
        
#         try:
#             with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
#                 cur.execute(sql, params)
#                 return [dict(row) for row in cur.fetchall()]
#         except Exception as e:
#             print(f"Error fetching clusters: {e}")
#             return []
    
#     def get_bias_comparison(self, cluster_id: str) -> Optional[Dict]:
#         """Get bias comparison for articles in a cluster"""
#         if not self.conn:
#             return None
        
#         sql = """
#         SELECT 
#             cluster_id,
#             json_agg(
#                 json_build_object(
#                     'id', id,
#                     'title', title,
#                     'source', source,
#                     'url', url,
#                     'summary', summary,
#                     'published_at', published_at,
#                     'bias_score', bias_score,
#                     'sentiment', sentiment,
#                     'subjectivity', subjectivity
#                 )
#             ) as articles,
#             AVG(bias_score) as avg_bias,
#             STDDEV(bias_score) as bias_std,
#             MIN(bias_score) as most_left,
#             MAX(bias_score) as most_right
#         FROM articles
#         WHERE cluster_id = %s
#         GROUP BY cluster_id;
#         """
        
#         try:
#             with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
#                 cur.execute(sql, [cluster_id])
#                 result = cur.fetchone()
#                 if result:
#                     return dict(result)
#                 return None
#         except Exception as e:
#             print(f"Error fetching bias comparison: {e}")
#             return None
    
#     def get_article_count_by_category(self, category: str) -> int:
#         """Get count of articles in a specific category"""
#         if not self.conn:
#             return 0
        
#         sql = "SELECT COUNT(*) FROM articles WHERE category = %s"
        
#         try:
#             with self.conn.cursor() as cur:
#                 cur.execute(sql, [category])
#                 return cur.fetchone()[0]
#         except Exception as e:
#             print(f"Error getting category count: {e}")
#             return 0
    
#     def get_category_stats(self) -> Dict[str, int]:
#         """Get article counts for all categories"""
#         if not self.conn:
#             return {}
        
#         sql = """
#         SELECT category, COUNT(*) as count 
#         FROM articles 
#         WHERE category IS NOT NULL 
#         GROUP BY category
#         """
        
#         try:
#             with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
#                 cur.execute(sql)
#                 return {row['category']: row['count'] for row in cur.fetchall()}
#         except Exception as e:
#             print(f"Error getting category stats: {e}")
#             return {}
    
#     def check_connection(self) -> bool:
#         """Check if database connection is alive"""
#         if not self.conn:
#             return False
#         try:
#             with self.conn.cursor() as cur:
#                 cur.execute("SELECT 1")
#             return True
#         except:
#             return False
    
#     def close(self):
#         """Close database connection"""
#         if self.conn:
#             self.conn.close()
#             print("Database connection closed")

# # Test function
# if __name__ == "__main__":
#     db = DatabaseManager()
    
#     # Test article
#     sample_article = {
#         'title': 'Test Article',
#         'source': 'Test Source',
#         'url': 'https://example.com/test-' + str(datetime.now().timestamp()),
#         'content': 'This is test content.',
#         'summary': 'Test summary.',
#         'published_at': datetime.utcnow(),
#         'language': 'en',
#         'word_count': 4,
#         'cluster_id': 'test_cluster',
#         'bias_score': 0.1,
#         'sentiment': 0.5,
#         'subjectivity': 0.3,
#         'emotional_language': 0.2,
#         'hedging_language': 0.4,
#         'lexical_diversity': 0.75,
#         'source_citations': 2,
#         'has_quotes': True
#     }
    
#     article_id = db.save_article(sample_article)
#     print(f"Saved article with ID: {article_id}")
    
#     articles = db.get_articles(limit=5)
#     print(f"Retrieved {len(articles)} articles")
    
#     db.close()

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
            import os
            from dotenv import load_dotenv
            load_dotenv()
            connection_string = os.getenv('DATABASE_URL', 'postgresql://postgres:password@localhost:5432/news_bias_db')
        
        self.connection_string = connection_string
        self.conn = None
        self.connect()
        self.init_schema()

    def connect(self):
        """Establish database connection (if fails, enable in-memory fallback)."""
        try:
            self.conn = psycopg2.connect(self.connection_string)
            print("Database connection established")
            self._in_memory = None
        except Exception as e:
            print(f"Error connecting to database: {e}")
            self.conn = None
            # fallback: in-memory store for development / testing
            self._in_memory = []
            self._next_in_memory_id = 1
            print("Using in-memory fallback store for articles (development mode)")

    def init_schema(self):
        """Initialize database schema (no-op when using in-memory fallback)."""
        if not self.conn:
            print("Skipping schema initialization (in-memory fallback active)")
            return
        
        schema_sql = """
        -- (same schema SQL as before)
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
            
            bias_score FLOAT,
            sentiment FLOAT,
            subjectivity FLOAT,
            emotional_language FLOAT,
            hedging_language FLOAT,
            lexical_diversity FLOAT,
            source_citations INTEGER,
            has_quotes BOOLEAN,
            
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_articles_published ON articles(published_at DESC);
        CREATE INDEX IF NOT EXISTS idx_articles_cluster ON articles(cluster_id);
        CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source);
        CREATE INDEX IF NOT EXISTS idx_articles_bias ON articles(bias_score);
        CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category);
        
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
        """Save or update an article. Returns article id (int) on success, or None on failure."""
        # If DB not available, use in-memory fallback
        if not self.conn:
            try:
                art = article.copy()
                # ensure required fields
                art.setdefault("title", "untitled")
                art.setdefault("source", "unknown")
                art.setdefault("url", f"local://{self._next_in_memory_id}")
                art.setdefault("published_at", datetime.utcnow())
                art["id"] = self._next_in_memory_id
                self._next_in_memory_id += 1
                self._in_memory.append(art)
                return art["id"]
            except Exception as e:
                print("In-memory save failed:", e)
                return None

        # Ensure published_at is a datetime object
        pub = article.get("published_at")
        if isinstance(pub, str):
            try:
                article["published_at"] = datetime.fromisoformat(pub)
            except Exception:
                article["published_at"] = datetime.utcnow()
        elif pub is None:
            article["published_at"] = datetime.utcnow()

        # Basic validation for NOT NULL fields
        if not article.get("title") or not article.get("source") or not article.get("url"):
            print("Article missing required fields (title/source/url). Skipping save.")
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
                row = cur.fetchone()
                if row and len(row) > 0:
                    article_id = row[0]
                else:
                    # fallback: query by url
                    cur.execute("SELECT id FROM articles WHERE url = %s", (article.get("url"),))
                    rr = cur.fetchone()
                    article_id = rr[0] if rr else None
            self.conn.commit()
            return article_id
        except Exception as e:
            print(f"Error saving article to DB: {e}")
            try:
                self.conn.rollback()
            except Exception:
                pass
            return None

    def get_articles(
        self,
        limit: int = 50,
        source: Optional[str] = None,
        category: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[Dict]:
        """Retrieve articles with optional filtering"""
        # If using in-memory fallback
        if not self.conn:
            if not hasattr(self, '_in_memory') or self._in_memory is None:
                return []
            # Simple filtering on in-memory store
            results = self._in_memory[:]
            if source:
                results = [a for a in results if a.get('source') == source]
            if category:
                results = [a for a in results if a.get('category') == category]
            if since:
                results = [a for a in results if a.get('published_at', datetime.min) >= since]
            return results[:limit]
        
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
            # In-memory fallback: group by cluster_id
            if not hasattr(self, '_in_memory') or self._in_memory is None:
                return []
            clusters_dict = {}
            for art in self._in_memory:
                cid = art.get('cluster_id')
                if not cid:
                    continue
                if cid not in clusters_dict:
                    clusters_dict[cid] = []
                clusters_dict[cid].append(art)
            # Build result
            result = []
            for cid, arts in clusters_dict.items():
                if len(arts) > 1:
                    result.append({
                        'cluster_id': cid,
                        'article_count': len(arts),
                        'representative_title': arts[0].get('title', ''),
                        'articles': arts
                    })
            return result
        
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
            # In-memory fallback
            if not hasattr(self, '_in_memory') or self._in_memory is None:
                return None
            arts = [a for a in self._in_memory if a.get('cluster_id') == cluster_id]
            if not arts:
                return None
            bias_scores = [a.get('bias_score') for a in arts if a.get('bias_score') is not None]
            return {
                'cluster_id': cluster_id,
                'articles': arts,
                'bias_distribution': {
                    'avg_bias': sum(bias_scores) / len(bias_scores) if bias_scores else None,
                    'most_left': min(bias_scores) if bias_scores else None,
                    'most_right': max(bias_scores) if bias_scores else None
                }
            }
        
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
            if not hasattr(self, '_in_memory') or self._in_memory is None:
                return 0
            return len([a for a in self._in_memory if a.get('category') == category])
        
        sql = "SELECT COUNT(*) FROM articles WHERE category = %s"
        
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, [category])
                return cur.fetchone()[0]
        except Exception as e:
            print(f"Error getting category count: {e}")
            return 0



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
        """Close database connection (and clear in-memory if used)."""
        if self.conn:
            try:
                self.conn.close()
                print("Database connection closed")
            except Exception as e:
                print("Error closing DB connection:", e)
        else:
            # keep in-memory store intact; print count for debugging
            if getattr(self, "_in_memory", None) is not None:
                print(f"In-memory store contains {len(self._in_memory)} articles (dev mode)")

