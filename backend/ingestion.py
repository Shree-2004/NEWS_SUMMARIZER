"""
News Ingestion Module
Fetches articles from RSS feeds and news APIs
"""

import feedparser
import requests
from newspaper import Article
from typing import List, Dict
from datetime import datetime
import time

class NewsIngester:
    def __init__(self):
        # Organized RSS feeds by category
        self.rss_feeds = {
            # General News
            'BBC News': {'url': 'http://feeds.bbci.co.uk/news/rss.xml', 'category': 'general'},
            'CNN': {'url': 'http://rss.cnn.com/rss/cnn_topstories.rss', 'category': 'general'},
            'Reuters': {'url': 'https://www.reutersagency.com/feed/', 'category': 'general'},
            
            # Politics
            'Politico': {'url': 'https://www.politico.com/rss/politics08.xml', 'category': 'politics'},
            'The Hill': {'url': 'https://thehill.com/feed/', 'category': 'politics'},
            
            # Business
            'WSJ': {'url': 'https://feeds.a.dj.com/rss/WSJcomUSBusiness.xml', 'category': 'business'},
            'Bloomberg': {'url': 'https://www.bloomberg.com/feed/podcast/etf-report.xml', 'category': 'business'},
            'Financial Times': {'url': 'https://www.ft.com/?format=rss', 'category': 'business'},
            
            # Technology
            'TechCrunch': {'url': 'https://techcrunch.com/feed/', 'category': 'technology'},
            'Wired': {'url': 'https://www.wired.com/feed/rss', 'category': 'technology'},
            'The Verge': {'url': 'https://www.theverge.com/rss/index.xml', 'category': 'technology'},
            
            # Sports
            'ESPN': {'url': 'https://www.espn.com/espn/rss/news', 'category': 'sports'},
            'Sports Illustrated': {'url': 'https://www.si.com/rss/si_topstories.rss', 'category': 'sports'},
            
            # Health
            'Health News': {'url': 'https://www.medicalnewstoday.com/rss/news.xml', 'category': 'health'},
            'WebMD': {'url': 'https://www.webmd.com/rss/rss.aspx?RSSSource=RSS_PUBLIC', 'category': 'health'},
            
            # Science
            'Science Daily': {'url': 'https://www.sciencedaily.com/rss/all.xml', 'category': 'science'},
            'Nature': {'url': 'https://www.nature.com/nature.rss', 'category': 'science'},
            
            # Entertainment
            'Variety': {'url': 'https://variety.com/feed/', 'category': 'entertainment'},
            'Hollywood Reporter': {'url': 'https://www.hollywoodreporter.com/feed/', 'category': 'entertainment'}
        }
        
        # Optional: Add NewsAPI key for broader coverage
        self.newsapi_key = None  # Set your API key here
    
    def fetch_articles(self, categories: List[str] = None) -> List[Dict]:
        """Fetch articles from all configured sources or specific categories"""
        all_articles = []
        
        # Filter feeds by category if specified
        feeds_to_fetch = self.rss_feeds
        if categories:
            feeds_to_fetch = {
                name: info for name, info in self.rss_feeds.items()
                if info['category'] in categories
            }
        
        # Fetch from RSS feeds
        for source_name, feed_info in feeds_to_fetch.items():
            try:
                feed_url = feed_info['url']
                category_hint = feed_info.get('category', 'general')
                articles = self.fetch_rss(source_name, feed_url, category_hint)
                all_articles.extend(articles)
                print(f"Fetched {len(articles)} articles from {source_name}")
                time.sleep(1)  # Rate limiting
            except Exception as e:
                print(f"Error fetching from {source_name}: {e}")
        
        # Optionally fetch from NewsAPI
        if self.newsapi_key and categories:
            try:
                articles = self.fetch_newsapi(categories)
                all_articles.extend(articles)
            except Exception as e:
                print(f"Error fetching from NewsAPI: {e}")
        
        return all_articles
    
    def fetch_rss(self, source_name: str, feed_url: str, category_hint: str = 'general') -> List[Dict]:
        """Fetch articles from a single RSS feed"""
        articles = []
        
        try:
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:10]:  # Limit per source
                article_data = {
                    'source': source_name,
                    'title': entry.get('title', ''),
                    'url': entry.get('link', ''),
                    'published_at': self.parse_date(entry.get('published', '')),
                    'raw_content': entry.get('summary', ''),
                    'category_hint': category_hint  # Hint for classifier
                }
                
                # Try to extract full article content
                try:
                    article_content = self.extract_article(article_data['url'])
                    if article_content:
                        article_data['content'] = article_content
                except:
                    article_data['content'] = article_data['raw_content']
                
                articles.append(article_data)
        
        except Exception as e:
            print(f"Error parsing RSS feed {feed_url}: {e}")
        
        return articles
    
    def extract_article(self, url: str) -> str:
        """Extract full article text using newspaper3k"""
        try:
            article = Article(url)
            article.download()
            article.parse()
            return article.text
        except:
            return None
    
    def fetch_newsapi(self, categories: List[str] = None) -> List[Dict]:
        """Fetch articles from NewsAPI (requires API key)"""
        articles = []
        
        if not self.newsapi_key:
            return articles
        
        # Map our categories to NewsAPI categories
        newsapi_category_map = {
            'business': 'business',
            'technology': 'technology',
            'sports': 'sports',
            'health': 'health',
            'science': 'science',
            'entertainment': 'entertainment',
            'politics': 'general',  # Politics falls under general
            'general': 'general'
        }
        
        categories_to_fetch = categories if categories else ['general']
        
        for category in categories_to_fetch:
            newsapi_cat = newsapi_category_map.get(category, 'general')
            
            url = 'https://newsapi.org/v2/top-headlines'
            params = {
                'apiKey': self.newsapi_key,
                'language': 'en',
                'category': newsapi_cat,
                'pageSize': 20
            }
            
            try:
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                for item in data.get('articles', []):
                    article_data = {
                        'source': item.get('source', {}).get('name', 'Unknown'),
                        'title': item.get('title', ''),
                        'url': item.get('url', ''),
                        'content': item.get('content', ''),
                        'published_at': self.parse_date(item.get('publishedAt', '')),
                        'category_hint': category
                    }
                    articles.append(article_data)
            
            except Exception as e:
                print(f"Error fetching {category} from NewsAPI: {e}")
        
        return articles
    
    def parse_date(self, date_str: str) -> datetime:
        """Parse various date formats to datetime"""
        if not date_str:
            return datetime.utcnow()
        
        try:
            # Try ISO format first
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            try:
                # Try RFC 2822 format (common in RSS)
                from email.utils import parsedate_to_datetime
                return parsedate_to_datetime(date_str)
            except:
                return datetime.utcnow()

# Test function
if __name__ == "__main__":
    ingester = NewsIngester()
    articles = ingester.fetch_articles()
    print(f"Total articles fetched: {len(articles)}")
    if articles:
        print(f"Sample article: {articles[0]}")