
"""
Unit tests for News Bias Analyzer
Run: pytest test_system.py
"""

import pytest
from datetime import datetime
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from preprocessing import ArticlePreprocessor
from bias_analyzer import BiasAnalyzer
from category_classifier import CategoryClassifier

# Test Preprocessing
def test_preprocessing():
    preprocessor = ArticlePreprocessor()
    
    article = {
        'title': 'Test Article',
        'source': 'Test Source',
        'url': 'https://example.com/test',
        'content': '<p>This is <b>HTML</b> content with some text that is long enough to pass validation. This article contains enough words to meet the minimum content length requirement for processing.</p>',
        'published_at': datetime.utcnow()
    }
    
    result = preprocessor.process(article)
    
    assert result is not None
    assert 'title' in result
    assert 'content' in result
    assert '<' not in result['content']  # HTML removed
    assert 'HTML' in result['content']  # Text preserved

def test_preprocessing_short_content():
    preprocessor = ArticlePreprocessor()
    
    article = {
        'title': 'Short',
        'source': 'Test',
        'url': 'https://example.com/short',
        'content': 'Too short',
        'published_at': datetime.utcnow()
    }
    
    result = preprocessor.process(article)
    assert result is None  # Should reject short content

# Test Bias Analysis
def test_bias_analysis():
    analyzer = BiasAnalyzer()
    
    article = {
        'title': 'Progressive Climate Policy',
        'content': '''
        The progressive new climate policy promotes equality and justice
        in environmental protections. According to officials, the reform
        aims to regulate emissions and protect workers rights.
        '''
    }
    
    result = analyzer.analyze(article)
    
    assert 'bias_score' in result
    assert 'sentiment' in result
    assert 'subjectivity' in result
    assert -1 <= result['bias_score'] <= 1
    assert -1 <= result['sentiment'] <= 1
    assert 0 <= result['subjectivity'] <= 1
    assert result['bias_score'] < 0  # Should detect left-leaning

def test_bias_analysis_right():
    analyzer = BiasAnalyzer()
    
    article = {
        'title': 'Conservative Tax Policy',
        'content': '''
        The conservative government announced lower taxes and deregulation
        to promote free market principles and individual liberty.
        Traditional values and border security remain priorities.
        '''
    }
    
    result = analyzer.analyze(article)
    assert result['bias_score'] > 0  # Should detect right-leaning

def test_bias_category():
    analyzer = BiasAnalyzer()
    
    assert analyzer.get_bias_category(-0.5) == "Left-leaning"
    assert analyzer.get_bias_category(0.5) == "Right-leaning"
    assert analyzer.get_bias_category(0.0) == "Neutral"

# Test Category Classification
def test_category_classification():
    classifier = CategoryClassifier()
    
    article = {
        'title': 'Apple Stock Hits Record High',
        'content': 'Apple Inc. shares reached all-time highs today as the company reported strong quarterly earnings and revenue growth.',
        'source': 'Financial News'
    }
    
    category = classifier.classify(article)
    assert category == 'business'

def test_category_classification_sports():
    classifier = CategoryClassifier()
    
    article = {
        'title': 'Lakers Win Championship',
        'content': 'The Los Angeles Lakers won the NBA championship in a thrilling game seven victory over their rivals.',
        'source': 'Sports Network'
    }
    
    category = classifier.classify(article)
    assert category == 'sports'

def test_category_classification_technology():
    classifier = CategoryClassifier()
    
    article = {
        'title': 'New AI Model Announced',
        'content': 'Tech company unveils groundbreaking artificial intelligence model with improved algorithms and capabilities.',
        'source': 'Tech News'
    }
    
    category = classifier.classify(article)
    assert category == 'technology'

# Integration Test
def test_full_pipeline():
    """Test complete processing pipeline"""
    
    # Create test article
    raw_article = {
        'title': 'Climate Summit Reaches Agreement',
        'source': 'Test News',
        'url': 'https://example.com/climate-summit',
        'content': '''
        <html><body>
        <p>World leaders at the climate summit announced a historic agreement
        on carbon emissions. According to summit officials, the progressive
        new policy promotes environmental justice and equality in climate action.
        The agreement includes measures to regulate emissions and support
        renewable energy development. This represents unprecedented global
        cooperation on environmental issues.</p>
        </body></html>
        ''',
        'published_at': datetime.utcnow()
    }
    
    # Preprocess
    preprocessor = ArticlePreprocessor()
    processed = preprocessor.process(raw_article)
    assert processed is not None
    
    # Classify category
    classifier = CategoryClassifier()
    category = classifier.classify(processed)
    assert category in ['politics', 'science', 'general']
    
    # Analyze bias
    analyzer = BiasAnalyzer()
    bias_results = analyzer.analyze(processed)
    
    assert 'bias_score' in bias_results
    assert 'sentiment' in bias_results
    assert bias_results['bias_score'] < 0  # Left-leaning article

# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])