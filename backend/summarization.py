"""
Article Summarization Module
Generates concise summaries using transformer models or extractive methods
"""

from transformers import pipeline
import torch
from typing import List
import re

class ArticleSummarizer:
    def __init__(self, use_gpu: bool = False):
        """
        Initialize summarizer with BART model
        Set use_gpu=True if you have CUDA available
        """
        self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        
        print("Loading BART summarization model...")
        try:
            # Use facebook/bart-large-cnn for better summaries
            self.model_name = "facebook/bart-large-cnn"
            self.summarizer = pipeline(
                "summarization",
                model=self.model_name,
                device=self.device
            )
        except Exception as e:
            print(f"Error loading BART model: {e}")
            print("Falling back to extractive summarization")
            self.summarizer = None
        
        # Parameters
        self.max_input_length = 1024
        self.summary_max_length = 150
        self.summary_min_length = 50
    
    def summarize(self, text: str) -> str:
        """
        Generate a summary of the article text
        Falls back to extractive summarization if model fails
        """
        if not text or len(text) < 100:
            return text
        
        try:
            if self.summarizer:
                return self.abstractive_summarize(text)
            else:
                return self.extractive_summarize(text)
        except Exception as e:
            print(f"Error summarizing: {e}")
            return self.extractive_summarize(text)
    
    def abstractive_summarize(self, text: str) -> str:
        """Generate abstractive summary using BART"""
        # Truncate text if too long
        words = text.split()
        if len(words) > self.max_input_length:
            text = ' '.join(words[:self.max_input_length])
        
        # Generate summary
        summary = self.summarizer(
            text,
            max_length=self.summary_max_length,
            min_length=self.summary_min_length,
            do_sample=False
        )
        
        return summary[0]['summary_text']
    
    def extractive_summarize(self, text: str, num_sentences: int = 3) -> str:
        """
        Generate extractive summary by selecting key sentences
        Fallback method when transformer model is unavailable
        """
        sentences = self.split_into_sentences(text)
        
        if len(sentences) <= num_sentences:
            return text
        
        # Score sentences based on simple heuristics
        scores = []
        for sentence in sentences:
            score = self.score_sentence(sentence, text)
            scores.append(score)
        
        # Get top sentences
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:num_sentences]
        top_indices.sort()  # Maintain original order
        
        summary = ' '.join([sentences[i] for i in top_indices])
        return summary
    
    def split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitter
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def score_sentence(self, sentence: str, full_text: str) -> float:
        """
        Score a sentence based on simple heuristics
        Higher score = more important
        """
        score = 0.0
        
        # Length penalty - prefer medium-length sentences
        word_count = len(sentence.split())
        if 10 <= word_count <= 30:
            score += 1.0
        elif word_count < 5:
            score -= 1.0
        
        # Position bonus - first few sentences often contain key info
        sentences = self.split_into_sentences(full_text)
        try:
            position = sentences.index(sentence)
            if position < 3:
                score += 0.5
        except:
            pass
        
        # Keyword density - check for important words
        important_words = ['said', 'announced', 'reported', 'according', 'new', 'first']
        for word in important_words:
            if word in sentence.lower():
                score += 0.3
        
        # Numeric data often important
        if re.search(r'\d+', sentence):
            score += 0.2
        
        # Proper nouns often indicate key entities
        proper_nouns = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', sentence)
        score += len(proper_nouns) * 0.1
        
        return score
    
    def batch_summarize(self, texts: List[str]) -> List[str]:
        """Summarize multiple texts efficiently"""
        summaries = []
        for text in texts:
            summary = self.summarize(text)
            summaries.append(summary)
        return summaries

# Test function
if __name__ == "__main__":
    summarizer = ArticleSummarizer(use_gpu=False)
    
    sample_text = """
    World leaders gathered today at the international climate summit to discuss 
    urgent measures to combat climate change. The summit, attended by representatives 
    from over 150 countries, aims to establish new carbon reduction targets for the 
    next decade. Scientists have warned that immediate action is necessary to limit 
    global temperature rise to 1.5 degrees Celsius above pre-industrial levels. 
    The summit will continue for three days, with key negotiations expected on 
    financing mechanisms for developing nations to transition to renewable energy. 
    Environmental activists have staged protests outside the venue, calling for 
    more ambitious commitments from world leaders.
    """
    
    summary = summarizer.summarize(sample_text)
    print("Original length:", len(sample_text.split()), "words")
    print("Summary length:", len(summary.split()), "words")
    print("\nSummary:", summary)