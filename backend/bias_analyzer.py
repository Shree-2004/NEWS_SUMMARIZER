# """
# Bias Analysis Module
# Analyzes political bias, sentiment, subjectivity, and media framing
# """

# from textblob import TextBlob
# import numpy as np
# from typing import Dict, List
# import re
# from collections import Counter

# class BiasAnalyzer:
#     def __init__(self):
#         # Political bias lexicons
#         self.left_keywords = [
#             'progressive', 'liberal', 'equality', 'justice', 'reform',
#             'regulation', 'welfare', 'diversity', 'climate action',
#             'universal healthcare', 'workers rights', 'union'
#         ]
        
#         self.right_keywords = [
#             'conservative', 'traditional', 'freedom', 'liberty', 'individual',
#             'free market', 'deregulation', 'security', 'defense',
#             'lower taxes', 'border security', 'law and order'
#         ]
        
#         # Emotional/loaded language indicators
#         self.emotional_words = [
#             'outrage', 'scandal', 'crisis', 'disaster', 'unprecedented',
#             'shocking', 'controversial', 'alarming', 'devastating'
#         ]
        
#         # Hedging language (indicates less bias)
#         self.hedging_words = [
#             'might', 'could', 'possibly', 'perhaps', 'allegedly',
#             'reportedly', 'according to', 'claims', 'suggests'
#         ]
    
#     def analyze(self, article: Dict) -> Dict:
#         """
#         Perform comprehensive bias analysis on an article
#         Returns dict with bias_score, sentiment, subjectivity, and other metrics
#         """
#         text = article.get('content', '')
#         title = article.get('title', '')
        
#         # Combine title and content for analysis (title weighted more)
#         full_text = f"{title} {title} {text}"
        
#         # Sentiment and subjectivity analysis
#         blob = TextBlob(full_text)
#         sentiment = blob.sentiment.polarity  # -1 to 1
#         subjectivity = blob.sentiment.subjectivity  # 0 to 1
        
#         # Political bias score
#         bias_score = self.calculate_political_bias(full_text)
        
#         # Additional metrics
#         emotional_score = self.calculate_emotional_language(full_text)
#         hedging_score = self.calculate_hedging(full_text)
        
#         # Lexical diversity (more diverse = potentially less biased)
#         lexical_diversity = self.calculate_lexical_diversity(full_text)
        
#         # Source credibility indicators
#         source_indicators = self.analyze_source_citations(text)
        
#         return {
#             'bias_score': bias_score,
#             'sentiment': sentiment,
#             'subjectivity': subjectivity,
#             'emotional_language': emotional_score,
#             'hedging_language': hedging_score,
#             'lexical_diversity': lexical_diversity,
#             'source_citations': source_indicators['citation_count'],
#             'has_quotes': source_indicators['has_quotes']
#         }
    
#     def calculate_political_bias(self, text: str) -> float:
#         """
#         Calculate political bias score
#         Returns: -1 (left) to +1 (right), 0 is neutral
#         """
#         text_lower = text.lower()
        
#         # Count keyword occurrences
#         left_count = sum(text_lower.count(keyword) for keyword in self.left_keywords)
#         right_count = sum(text_lower.count(keyword) for keyword in self.right_keywords)
        
#         total = left_count + right_count
#         if total == 0:
#             return 0.0
        
#         # Calculate normalized score
#         bias = (right_count - left_count) / total
        
#         # Apply sigmoid-like smoothing to prevent extreme values
#         bias = np.tanh(bias)
        
#         return float(bias)
    
#     def calculate_emotional_language(self, text: str) -> float:
#         """
#         Calculate emotional language score
#         Higher score = more emotional/loaded language
#         """
#         text_lower = text.lower()
#         words = text_lower.split()
        
#         if not words:
#             return 0.0
        
#         emotional_count = sum(text_lower.count(word) for word in self.emotional_words)
#         score = emotional_count / len(words) * 100  # Percentage
        
#         return min(score, 1.0)  # Cap at 1.0
    
#     def calculate_hedging(self, text: str) -> float:
#         """
#         Calculate hedging language score
#         Higher score = more cautious/balanced language
#         """
#         text_lower = text.lower()
#         words = text_lower.split()
        
#         if not words:
#             return 0.0
        
#         hedging_count = sum(text_lower.count(phrase) for phrase in self.hedging_words)
#         score = hedging_count / len(words) * 100
        
#         return min(score, 1.0)
    
#     def calculate_lexical_diversity(self, text: str) -> float:
#         """
#         Calculate type-token ratio (unique words / total words)
#         Higher diversity can indicate more nuanced writing
#         """
#         words = re.findall(r'\b\w+\b', text.lower())
        
#         if not words:
#             return 0.0
        
#         unique_words = len(set(words))
#         total_words = len(words)
        
#         return unique_words / total_words
    
#     def analyze_source_citations(self, text: str) -> Dict:
#         """
#         Analyze presence of source citations and quotes
#         More citations generally indicate more balanced reporting
#         """
#         # Count phrases indicating attribution
#         attribution_patterns = [
#             r'according to',
#             r'reported by',
#             r'said (?:in|at|during)',
#             r'sources (?:say|told)',
#             r'spokesperson',
#             r'in a statement'
#         ]
        
#         citation_count = 0
#         for pattern in attribution_patterns:
#             citation_count += len(re.findall(pattern, text, re.IGNORECASE))
        
#         # Check for direct quotes
#         has_quotes = bool(re.search(r'"[^"]+"', text))
        
#         return {
#             'citation_count': citation_count,
#             'has_quotes': has_quotes
#         }
    
#     def get_bias_category(self, bias_score: float) -> str:
#         """Convert numeric bias score to category label"""
#         if bias_score < -0.3:
#             return "Left-leaning"
#         elif bias_score > 0.3:
#             return "Right-leaning"
#         elif -0.15 <= bias_score <= 0.15:
#             return "Neutral"
#         elif bias_score < 0:
#             return "Slightly left"
#         else:
#             return "Slightly right"
    
#     def compare_articles(self, articles: List[Dict]) -> Dict:
#         """
#         Compare bias across multiple articles about the same story
#         """
#         if not articles:
#             return {}
        
#         bias_scores = [a.get('bias_score', 0) for a in articles]
#         sentiments = [a.get('sentiment', 0) for a in articles]
        
#         return {
#             'avg_bias': np.mean(bias_scores),
#             'bias_std': np.std(bias_scores),
#             'bias_range': max(bias_scores) - min(bias_scores),
#             'avg_sentiment': np.mean(sentiments),
#             'most_left': min(bias_scores),
#             'most_right': max(bias_scores)
#         }

# # Test function
# if __name__ == "__main__":
#     analyzer = BiasAnalyzer()
    
#     sample_article = {
#         'title': 'Climate Summit Achieves Historic Agreement',
#         'content': '''
#         World leaders announced a groundbreaking climate agreement today,
#         according to officials at the summit. The progressive new policies
#         aim to promote equality in environmental protections while ensuring
#         economic justice for developing nations. "This represents unprecedented
#         global cooperation," said the summit spokesperson. Sources close to
#         the negotiations reported that the deal includes provisions for
#         renewable energy investments and carbon reduction targets.
#         '''
#     }
    
#     results = analyzer.analyze(sample_article)
#     print("Bias Analysis Results:")
#     print(f"Political Bias: {results['bias_score']:.3f} ({analyzer.get_bias_category(results['bias_score'])})")
#     print(f"Sentiment: {results['sentiment']:.3f}")
#     print(f"Subjectivity: {results['subjectivity']:.3f}")
#     print(f"Emotional Language: {results['emotional_language']:.3f}")
#     print(f"Hedging Language: {results['hedging_language']:.3f}")
#     print(f"Source Citations: {results['source_citations']}")


# backend/bias_analyzer.py
"""
Bias Analysis Module
Analyzes political bias, sentiment, subjectivity, and media framing
"""

from textblob import TextBlob
import numpy as np
from typing import Dict, List
import re
import logging

logger = logging.getLogger(__name__)


class BiasAnalyzer:
    def __init__(self):
        # Political bias lexicons (lowercased)
        self.left_keywords = [
            'progressive', 'liberal', 'equality', 'justice', 'reform',
            'regulation', 'welfare', 'diversity', 'climate action',
            'universal healthcare', 'workers rights', 'union'
        ]

        self.right_keywords = [
            'conservative', 'traditional', 'freedom', 'liberty', 'individual',
            'free market', 'deregulation', 'security', 'defense',
            'lower taxes', 'border security', 'law and order'
        ]

        # Emotional/loaded language indicators (lowercased)
        self.emotional_words = [
            'outrage', 'scandal', 'crisis', 'disaster', 'unprecedented',
            'shocking', 'controversial', 'alarming', 'devastating'
        ]

        # Hedging language (indicates less bias)
        self.hedging_words = [
            'might', 'could', 'possibly', 'perhaps', 'allegedly',
            'reportedly', 'according to', 'claims', 'suggests'
        ]

        # compile regexes for faster repeated matching
        # exact-word regex for keywords (handles multi-word phrases too)
        self._left_regex = re.compile(r'\b(?:' + '|'.join(map(re.escape, self.left_keywords)) + r')\b', flags=re.IGNORECASE)
        self._right_regex = re.compile(r'\b(?:' + '|'.join(map(re.escape, self.right_keywords)) + r')\b', flags=re.IGNORECASE)
        self._emotional_regex = re.compile(r'\b(?:' + '|'.join(map(re.escape, self.emotional_words)) + r')\b', flags=re.IGNORECASE)
        self._hedging_regex = re.compile('|'.join(map(re.escape, self.hedging_words)), flags=re.IGNORECASE)

    def analyze(self, article: Dict) -> Dict:
        """
        Perform comprehensive bias analysis on an article
        Returns dict with bias_score, sentiment, subjectivity, and other metrics
        """
        text = article.get('content', '') or ''
        title = article.get('title', '') or ''

        # Combine title and content for analysis (title weighted more)
        full_text = f"{title} {title} {text}"

        # Sentiment and subjectivity analysis (robust)
        try:
            blob = TextBlob(full_text)
            sentiment = float(blob.sentiment.polarity)  # -1 to 1
            subjectivity = float(blob.sentiment.subjectivity)  # 0 to 1
        except Exception as e:
            logger.exception("TextBlob sentiment failed: %s", e)
            sentiment = 0.0
            subjectivity = 0.0

        # Political bias score
        bias_score = self.calculate_political_bias(full_text)

        # Additional metrics
        emotional_score = self.calculate_emotional_language(full_text)
        hedging_score = self.calculate_hedging(full_text)

        # Lexical diversity (more diverse = potentially less biased)
        lexical_diversity = self.calculate_lexical_diversity(full_text)

        # Source credibility indicators
        source_indicators = self.analyze_source_citations(text)

        return {
            'bias_score': bias_score,
            'sentiment': sentiment,
            'subjectivity': subjectivity,
            'emotional_language': emotional_score,
            'hedging_language': hedging_score,
            'lexical_diversity': lexical_diversity,
            'source_citations': source_indicators['citation_count'],
            'has_quotes': source_indicators['has_quotes']
        }

    def calculate_political_bias(self, text: str) -> float:
        """
        Calculate political bias score
        Returns: -1 (left) to +1 (right), 0 is neutral
        """
        if not text:
            return 0.0

        left_count = len(self._left_regex.findall(text))
        right_count = len(self._right_regex.findall(text))

        total = left_count + right_count
        if total == 0:
            return 0.0

        bias = (right_count - left_count) / total
        bias = np.tanh(bias)  # smooth
        return float(bias)

    def calculate_emotional_language(self, text: str) -> float:
        """
        Calculate emotional language score (0..1)
        """
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return 0.0

        emotional_count = len(self._emotional_regex.findall(text))
        score = emotional_count / len(words)
        return float(min(score, 1.0))

    def calculate_hedging(self, text: str) -> float:
        """
        Calculate hedging language score (0..1)
        """
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return 0.0

        hedging_count = len(self._hedging_regex.findall(text))
        score = hedging_count / len(words)
        return float(min(score, 1.0))

    def calculate_lexical_diversity(self, text: str) -> float:
        """
        Calculate type-token ratio (unique words / total words)
        """
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return 0.0
        unique_words = len(set(words))
        total_words = len(words)
        return float(unique_words / total_words)

    def analyze_source_citations(self, text: str) -> Dict:
        """
        Analyze presence of source citations and quotes
        """
        attribution_patterns = [
            r'according to',
            r'reported by',
            r'said (?:in|at|during|that)',
            r'sources (?:say|told)',
            r'spokesperson',
            r'in a statement'
        ]

        citation_count = 0
        for pattern in attribution_patterns:
            citation_count += len(re.findall(pattern, text, re.IGNORECASE))

        has_quotes = bool(re.search(r'"[^"]+"', text))
        return {
            'citation_count': citation_count,
            'has_quotes': has_quotes
        }

    def get_bias_category(self, bias_score: float) -> str:
        """Convert numeric bias score to category label"""
        if bias_score < -0.3:
            return "Left-leaning"
        elif bias_score > 0.3:
            return "Right-leaning"
        elif -0.15 <= bias_score <= 0.15:
            return "Neutral"
        elif bias_score < 0:
            return "Slightly left"
        else:
            return "Slightly right"

    def compare_articles(self, articles: List[Dict]) -> Dict:
        """Compare bias across multiple articles about the same story"""
        if not articles:
            return {}
        # ensure we have computed bias scores
        bias_scores = []
        sentiments = []
        for a in articles:
            if 'bias_score' in a:
                bias_scores.append(a['bias_score'])
            else:
                bias_scores.append(self.calculate_political_bias(a.get('content', '') or ''))
            sentiments.append(a.get('sentiment', 0.0))

        return {
            'avg_bias': float(np.mean(bias_scores)),
            'bias_std': float(np.std(bias_scores)),
            'bias_range': float(max(bias_scores) - min(bias_scores)),
            'avg_sentiment': float(np.mean(sentiments)),
            'most_left': float(min(bias_scores)),
            'most_right': float(max(bias_scores))
        }


# quick local test
if __name__ == "__main__":
    analyzer = BiasAnalyzer()
    sample_article = {
        'title': 'Climate Summit Achieves Historic Agreement',
        'content': '''
        World leaders announced a groundbreaking climate agreement today,
        according to officials at the summit. The progressive new policies
        aim to promote equality in environmental protections while ensuring
        economic justice for developing nations. "This represents unprecedented
        global cooperation," said the summit spokesperson. Sources close to
        the negotiations reported that the deal includes provisions for
        renewable energy investments and carbon reduction targets.
        '''
    }
    results = analyzer.analyze(sample_article)
    print(results)
    print("Category:", analyzer.get_bias_category(results['bias_score']))
