"""
Category Classification Module
Classifies articles into categories like politics, business, sports, etc.
"""

from typing import Dict, List
import re
from collections import Counter

class CategoryClassifier:
    def __init__(self):
        # Category keywords with weights
        self.category_keywords = {
            'politics': {
                'keywords': [
                    'government', 'election', 'president', 'congress', 'senate',
                    'parliament', 'minister', 'policy', 'legislation', 'vote',
                    'political', 'democrat', 'republican', 'campaign', 'bill',
                    'law', 'administration', 'governor', 'mayor', 'summit'
                ],
                'weight': 1.0
            },
            'business': {
                'keywords': [
                    'economy', 'market', 'stock', 'company', 'revenue', 'profit',
                    'investment', 'business', 'trade', 'financial', 'corporate',
                    'ceo', 'earnings', 'share', 'industry', 'merger', 'acquisition',
                    'startup', 'entrepreneur', 'investor', 'economic'
                ],
                'weight': 1.0
            },
            'technology': {
                'keywords': [
                    'technology', 'tech', 'software', 'hardware', 'ai', 'artificial intelligence',
                    'computer', 'internet', 'digital', 'app', 'smartphone', 'cyber',
                    'data', 'algorithm', 'cloud', 'coding', 'programming', 'innovation',
                    'startup', 'silicon valley', 'gadget', 'robot', 'automation'
                ],
                'weight': 1.0
            },
            'sports': {
                'keywords': [
                    'sports', 'game', 'team', 'player', 'coach', 'championship',
                    'tournament', 'match', 'score', 'win', 'loss', 'football',
                    'basketball', 'baseball', 'soccer', 'tennis', 'golf', 'olympics',
                    'athlete', 'league', 'season', 'playoff', 'final'
                ],
                'weight': 1.0
            },
            'health': {
                'keywords': [
                    'health', 'medical', 'hospital', 'doctor', 'patient', 'disease',
                    'treatment', 'medicine', 'drug', 'vaccine', 'therapy', 'clinical',
                    'diagnosis', 'healthcare', 'pandemic', 'virus', 'infection',
                    'wellness', 'fitness', 'mental health', 'nutrition'
                ],
                'weight': 1.0
            },
            'science': {
                'keywords': [
                    'science', 'research', 'study', 'scientist', 'discovery',
                    'experiment', 'laboratory', 'physics', 'chemistry', 'biology',
                    'space', 'nasa', 'climate', 'environment', 'energy', 'fossil',
                    'renewable', 'carbon', 'species', 'evolution', 'genome'
                ],
                'weight': 1.0
            },
            'entertainment': {
                'keywords': [
                    'entertainment', 'movie', 'film', 'actor', 'actress', 'director',
                    'music', 'album', 'concert', 'celebrity', 'show', 'series',
                    'netflix', 'streaming', 'hollywood', 'award', 'grammy', 'oscar',
                    'box office', 'release', 'premiere', 'festival'
                ],
                'weight': 1.0
            },
            'world': {
                'keywords': [
                    'international', 'global', 'country', 'nation', 'foreign',
                    'diplomatic', 'treaty', 'united nations', 'conflict', 'war',
                    'peace', 'refugee', 'humanitarian', 'crisis', 'border'
                ],
                'weight': 0.8
            }
        }
        
        # Source-based category hints
        self.source_hints = {
            'sports': ['espn', 'sports illustrated', 'sporting news', 'the athletic'],
            'business': ['wsj', 'wall street journal', 'bloomberg', 'forbes', 'financial times'],
            'technology': ['techcrunch', 'wired', 'the verge', 'ars technica', 'engadget'],
            'entertainment': ['variety', 'hollywood reporter', 'entertainment weekly'],
            'health': ['medscape', 'health', 'medical news']
        }
    
    def classify(self, article: Dict) -> str:
        """
        Classify article into a category
        Returns: category name (e.g., 'politics', 'business', etc.)
        """
        text = f"{article.get('title', '')} {article.get('content', '')[:1000]}".lower()
        source = article.get('source', '').lower()
        
        # Check source hints first (high confidence)
        for category, sources in self.source_hints.items():
            if any(hint in source for hint in sources):
                return category
        
        # Score each category based on keyword matches
        scores = {}
        
        for category, data in self.category_keywords.items():
            score = 0
            keywords = data['keywords']
            weight = data['weight']
            
            for keyword in keywords:
                # Count occurrences of each keyword
                count = text.count(keyword)
                
                # Title matches get higher weight
                title = article.get('title', '').lower()
                if keyword in title:
                    count += 3
                
                score += count * weight
            
            scores[category] = score
        
        # Get category with highest score
        if scores:
            best_category = max(scores.items(), key=lambda x: x[1])
            
            # Only return category if score is above threshold
            if best_category[1] > 0:
                return best_category[0]
        
        # Default to 'general' if no clear category
        return 'general'
    
    def classify_batch(self, articles: List[Dict]) -> List[str]:
        """Classify multiple articles"""
        return [self.classify(article) for article in articles]
    
    def get_category_distribution(self, articles: List[Dict]) -> Dict[str, int]:
        """Get distribution of categories across articles"""
        categories = self.classify_batch(articles)
        return dict(Counter(categories))
    
    def suggest_category_from_url(self, url: str) -> str:
        """Suggest category based on URL patterns"""
        url_lower = url.lower()
        
        category_patterns = {
            'sports': ['/sports/', '/games/', '/teams/'],
            'business': ['/business/', '/finance/', '/economy/', '/markets/'],
            'technology': ['/tech/', '/technology/', '/gadgets/', '/science/tech'],
            'politics': ['/politics/', '/government/', '/elections/'],
            'health': ['/health/', '/medical/', '/wellness/'],
            'entertainment': ['/entertainment/', '/movies/', '/music/', '/celebrities/'],
            'science': ['/science/', '/research/', '/environment/']
        }
        
        for category, patterns in category_patterns.items():
            if any(pattern in url_lower for pattern in patterns):
                return category
        
        return 'general'

# Test function
if __name__ == "__main__":
    classifier = CategoryClassifier()
    
    test_articles = [
        {
            'title': 'Biden Signs New Climate Legislation',
            'content': 'President Biden signed a new bill today addressing climate policy and environmental regulations...',
            'source': 'CNN'
        },
        {
            'title': 'Apple Stock Hits All-Time High',
            'content': 'Apple Inc. shares reached record levels today as investors responded to strong quarterly earnings...',
            'source': 'Financial Times'
        },
        {
            'title': 'Lakers Win Championship',
            'content': 'The Los Angeles Lakers won the NBA championship after a thrilling game seven victory...',
            'source': 'ESPN'
        },
        {
            'title': 'New AI Model Breaks Records',
            'content': 'Researchers unveiled a new artificial intelligence model that outperforms previous systems...',
            'source': 'TechCrunch'
        }
    ]
    
    for article in test_articles:
        category = classifier.classify(article)
        print(f"'{article['title']}' -> {category}")