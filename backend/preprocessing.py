"""
Article Preprocessing Module
Cleans HTML, extracts text, detects language, normalizes content
"""

import re
from bs4 import BeautifulSoup
from typing import Dict, Optional
import langdetect
from datetime import datetime

class ArticlePreprocessor:
    def __init__(self):
        self.min_content_length = 100
        self.max_content_length = 50000
    
    def process(self, article: Dict) -> Optional[Dict]:
        """Process a single article through the preprocessing pipeline"""
        try:
            # Clean and extract text
            cleaned_content = self.clean_html(article.get('content', ''))
            
            # Validate content length
            if len(cleaned_content) < self.min_content_length:
                return None
            
            # Detect language
            language = self.detect_language(cleaned_content)
            if language != 'en':
                return None  # Only process English articles
            
            # Normalize and clean
            cleaned_content = self.normalize_text(cleaned_content)
            cleaned_title = self.normalize_text(article.get('title', ''))
            
            # Build processed article
            processed = {
                'title': cleaned_title,
                'source': article.get('source', 'Unknown'),
                'url': article.get('url', ''),
                'content': cleaned_content,
                'published_at': article.get('published_at', datetime.utcnow()),
                'language': language,
                'word_count': len(cleaned_content.split()),
                'processed_at': datetime.utcnow()
            }
            
            return processed
        
        except Exception as e:
            print(f"Error processing article: {e}")
            return None
    
    def clean_html(self, html_content: str) -> str:
        """Remove HTML tags and extract clean text"""
        if not html_content:
            return ""
        
        # Parse HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(['script', 'style', 'meta', 'link']):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def normalize_text(self, text: str) -> str:
        """Normalize text by removing extra whitespace and special characters"""
        if not text:
            return ""
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Fix common unicode issues
        text = text.replace('\u2019', "'")
        text = text.replace('\u2018', "'")
        text = text.replace('\u201c', '"')
        text = text.replace('\u201d', '"')
        text = text.replace('\u2013', '-')
        text = text.replace('\u2014', '--')
        
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def detect_language(self, text: str) -> str:
        """Detect the language of the text"""
        try:
            if not text or len(text) < 20:
                return 'unknown'
            return langdetect.detect(text)
        except:
            return 'unknown'
    
    def extract_metadata(self, article: Dict) -> Dict:
        """Extract additional metadata from article"""
        metadata = {}
        
        content = article.get('content', '')
        
        # Count sentences
        sentences = re.split(r'[.!?]+', content)
        metadata['sentence_count'] = len([s for s in sentences if s.strip()])
        
        # Count paragraphs
        paragraphs = content.split('\n\n')
        metadata['paragraph_count'] = len([p for p in paragraphs if p.strip()])
        
        # Average sentence length
        words = content.split()
        if metadata['sentence_count'] > 0:
            metadata['avg_sentence_length'] = len(words) / metadata['sentence_count']
        else:
            metadata['avg_sentence_length'] = 0
        
        return metadata

# Test function
if __name__ == "__main__":
    preprocessor = ArticlePreprocessor()
    
    sample_article = {
        'title': 'Test Article Title',
        'source': 'Test Source',
        'url': 'https://example.com/article',
        'content': '<html><body><p>This is a test article with some <b>HTML</b> content.</p></body></html>',
        'published_at': datetime.utcnow()
    }
    
    processed = preprocessor.process(sample_article)
    print("Processed article:", processed)