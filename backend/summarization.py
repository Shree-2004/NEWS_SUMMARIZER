# """
# Article Summarization Module
# Generates concise summaries using transformer models or extractive methods
# """

# from transformers import pipeline
# import torch
# from typing import List
# import re

# class ArticleSummarizer:
#     def __init__(self, use_gpu: bool = False):
#         """
#         Initialize summarizer with BART model
#         Set use_gpu=True if you have CUDA available
#         """
#         self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        
#         print("Loading BART summarization model...")
#         try:
#             # Use facebook/bart-large-cnn for better summaries
#             self.model_name = "facebook/bart-large-cnn"
#             self.summarizer = pipeline(
#                 "summarization",
#                 model=self.model_name,
#                 device=self.device
#             )
#         except Exception as e:
#             print(f"Error loading BART model: {e}")
#             print("Falling back to extractive summarization")
#             self.summarizer = None
        
#         # Parameters
#         self.max_input_length = 1024
#         self.summary_max_length = 150
#         self.summary_min_length = 50
    
#     def summarize(self, text: str) -> str:
#         """
#         Generate a summary of the article text
#         Falls back to extractive summarization if model fails
#         """
#         if not text or len(text) < 100:
#             return text
        
#         try:
#             if self.summarizer:
#                 return self.abstractive_summarize(text)
#             else:
#                 return self.extractive_summarize(text)
#         except Exception as e:
#             print(f"Error summarizing: {e}")
#             return self.extractive_summarize(text)
    
#     def abstractive_summarize(self, text: str) -> str:
#         """Generate abstractive summary using BART"""
#         # Truncate text if too long
#         words = text.split()
#         if len(words) > self.max_input_length:
#             text = ' '.join(words[:self.max_input_length])
        
#         # Generate summary
#         summary = self.summarizer(
#             text,
#             max_length=self.summary_max_length,
#             min_length=self.summary_min_length,
#             do_sample=False
#         )
        
#         return summary[0]['summary_text']
    
#     def extractive_summarize(self, text: str, num_sentences: int = 3) -> str:
#         """
#         Generate extractive summary by selecting key sentences
#         Fallback method when transformer model is unavailable
#         """
#         sentences = self.split_into_sentences(text)
        
#         if len(sentences) <= num_sentences:
#             return text
        
#         # Score sentences based on simple heuristics
#         scores = []
#         for sentence in sentences:
#             score = self.score_sentence(sentence, text)
#             scores.append(score)
        
#         # Get top sentences
#         top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:num_sentences]
#         top_indices.sort()  # Maintain original order
        
#         summary = ' '.join([sentences[i] for i in top_indices])
#         return summary
    
#     def split_into_sentences(self, text: str) -> List[str]:
#         """Split text into sentences"""
#         # Simple sentence splitter
#         sentences = re.split(r'(?<=[.!?])\s+', text)
#         return [s.strip() for s in sentences if s.strip()]
    
#     def score_sentence(self, sentence: str, full_text: str) -> float:
#         """
#         Score a sentence based on simple heuristics
#         Higher score = more important
#         """
#         score = 0.0
        
#         # Length penalty - prefer medium-length sentences
#         word_count = len(sentence.split())
#         if 10 <= word_count <= 30:
#             score += 1.0
#         elif word_count < 5:
#             score -= 1.0
        
#         # Position bonus - first few sentences often contain key info
#         sentences = self.split_into_sentences(full_text)
#         try:
#             position = sentences.index(sentence)
#             if position < 3:
#                 score += 0.5
#         except:
#             pass
        
#         # Keyword density - check for important words
#         important_words = ['said', 'announced', 'reported', 'according', 'new', 'first']
#         for word in important_words:
#             if word in sentence.lower():
#                 score += 0.3
        
#         # Numeric data often important
#         if re.search(r'\d+', sentence):
#             score += 0.2
        
#         # Proper nouns often indicate key entities
#         proper_nouns = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', sentence)
#         score += len(proper_nouns) * 0.1
        
#         return score
    
#     def batch_summarize(self, texts: List[str]) -> List[str]:
#         """Summarize multiple texts efficiently"""
#         summaries = []
#         for text in texts:
#             summary = self.summarize(text)
#             summaries.append(summary)
#         return summaries

# # Test function
# if __name__ == "__main__":
#     summarizer = ArticleSummarizer(use_gpu=False)
    
#     sample_text = """
#     World leaders gathered today at the international climate summit to discuss 
#     urgent measures to combat climate change. The summit, attended by representatives 
#     from over 150 countries, aims to establish new carbon reduction targets for the 
#     next decade. Scientists have warned that immediate action is necessary to limit 
#     global temperature rise to 1.5 degrees Celsius above pre-industrial levels. 
#     The summit will continue for three days, with key negotiations expected on 
#     financing mechanisms for developing nations to transition to renewable energy. 
#     Environmental activists have staged protests outside the venue, calling for 
#     more ambitious commitments from world leaders.
#     """
    
#     summary = summarizer.summarize(sample_text)
#     print("Original length:", len(sample_text.split()), "words")
#     print("Summary length:", len(summary.split()), "words")
#     print("\nSummary:", summary)

"""
Robust Article Summarizer (drop-in replacement)
- Chunk-safe abstractive summarization using a seq2seq model (BART by default)
- Extractive fallback when model is unavailable or fails
- Avoids "index out of range" by token-aware chunking
"""

from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import torch
from typing import List
import re

class ArticleSummarizer:
    def __init__(self, model_name: str = "facebook/bart-large-cnn", use_gpu: bool = False):
        self.model_name = model_name
        self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        self.summarizer = None
        self.tokenizer = None
        self.model = None

        # default parameters (can be tuned)
        self.summary_max_length = 120
        self.summary_min_length = 30
        self.overlap_tokens = 80  # overlap between chunks to keep context
        self.safe_chunk_offset = 10

        try:
            print(f"Loading summarization model {model_name} (device={self.device}) ...")
            self.tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=True)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
            self.summarizer = pipeline(
                "summarization",
                model=self.model,
                tokenizer=self.tokenizer,
                device=self.device
            )
            # model_max_length may be None for some tokenizers; provide fallback
            self.max_input_tokens = getattr(self.tokenizer, "model_max_length", 1024) or 1024
        except Exception as e:
            print(f"Warning: failed to load abstractive model ({e}); falling back to extractive summarizer.")
            self.summarizer = None
            self.tokenizer = None
            self.model = None
            self.max_input_tokens = 1024

    # ---------- Chunking helpers ----------
    def _token_count(self, text: str) -> int:
        if not self.tokenizer:
            return len(text.split())
        toks = self.tokenizer.encode(text, add_special_tokens=False)
        return len(toks)

    def _chunks_from_text(self, text: str) -> List[str]:
        """
        Split text into token-aware overlapping chunks that fit the model max input size.
        Returns list of text-chunks (decoded).
        """
        if not text:
            return []
        if not self.tokenizer:
            # fallback: naive word-based chunking
            words = text.split()
            chunk_words = self.max_input_tokens - self.safe_chunk_offset
            if len(words) <= chunk_words:
                return [text]
            chunks = []
            start = 0
            while start < len(words):
                end = min(start + chunk_words, len(words))
                chunks.append(" ".join(words[start:end]))
                if end == len(words):
                    break
                start = end - int(self.overlap_tokens / 2)
            return chunks

        toks = self.tokenizer.encode(text, add_special_tokens=False)
        n = len(toks)
        if n <= (self.max_input_tokens - self.safe_chunk_offset):
            # short enough
            return [text]

        chunks = []
        chunk_size = self.max_input_tokens - self.safe_chunk_offset
        start = 0
        while start < n:
            end = min(start + chunk_size, n)
            chunk_toks = toks[start:end]
            chunk_text = self.tokenizer.decode(chunk_toks, skip_special_tokens=True, clean_up_tokenization_spaces=True)
            chunks.append(chunk_text)
            if end == n:
                break
            start = max(0, end - self.overlap_tokens)
        return chunks

    # ---------- Abstractive summarization ----------
    def _abstractive_summary_for_chunk(self, text: str) -> str:
        """
        Summarize a single chunk using the pipeline with truncation safety.
        """
        if not self.summarizer:
            raise RuntimeError("Abstractive summarizer not available")
        # Use truncation to be safe and explicit
        try:
            out = self.summarizer(
                text,
                max_length=self.summary_max_length,
                min_length=self.summary_min_length,
                truncation=True
            )
            return out[0]["summary_text"].strip()
        except Exception as e:
            # bubble up to caller
            raise

    def abstractive_summarize(self, text: str) -> str:
        """
        Robust abstractive summarization:
        - chunk long text
        - summarize each chunk
        - if multiple chunk-summaries, summarize the concatenation to make one final summary
        """
        if not text or not text.strip():
            return ""

        chunks = self._chunks_from_text(text)
        if len(chunks) == 0:
            return ""

        # If only one chunk, try direct summarization
        if len(chunks) == 1:
            try:
                return self._abstractive_summary_for_chunk(chunks[0])
            except Exception as e:
                print("Error summarizing single chunk:", e)
                return self.extractive_summarize(text)

        # Multiple chunks: summarize each, then summarize combined summaries
        chunk_summaries = []
        for ch in chunks:
            try:
                s = self._abstractive_summary_for_chunk(ch)
                if s:
                    chunk_summaries.append(s)
            except Exception as e:
                print("Chunk summarization error (continuing):", e)
                continue

        if not chunk_summaries:
            return self.extractive_summarize(text)

        if len(chunk_summaries) == 1:
            return chunk_summaries[0]

        combined = " ".join(chunk_summaries)
        # try to compress combined summaries into a final one
        try:
            final = self._abstractive_summary_for_chunk(combined)
            return final
        except Exception as e:
            # fallback: return joined chunk summaries trimmed
            print("Final compression summarization failed, returning chunk summaries:", e)
            return " ".join(chunk_summaries)[: self.summary_max_length * 3]

    # ---------- Extractive fallback ----------
    def extractive_summarize(self, text: str, num_sentences: int = 3) -> str:
        """
        Lightweight extractive summarizer based on sentence scoring heuristics.
        Safe fallback when model is not available.
        """
        sentences = self.split_into_sentences(text)
        if not sentences:
            return ""
        if len(sentences) <= num_sentences:
            return " ".join(sentences)

        scores = [self.score_sentence(s, text) for s in sentences]
        top_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:num_sentences]
        top_idx.sort()
        return " ".join([sentences[i] for i in top_idx])

    # ---------- Utilities ----------
    def summarize(self, text: str) -> str:
        """
        Public entry: attempts abstractive summarization, falls back to extractive.
        """
        if not text or not text.strip():
            return ""
        # short content -> return as-is (or a short extractive summary)
        if len(text.split()) < 30:
            return text.strip()

        if self.summarizer:
            try:
                return self.abstractive_summarize(text)
            except Exception as e:
                print("Abstractive summarization failed, falling back to extractive:", e)
                return self.extractive_summarize(text)
        else:
            return self.extractive_summarize(text)

    def batch_summarize(self, texts: List[str]) -> List[str]:
        """Summarize multiple texts (serially). Could be optimized to batch pipeline calls."""
        return [self.summarize(t) for t in texts]

    # Simple sentence utils copied from prior logic
    def split_into_sentences(self, text: str) -> List[str]:
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def score_sentence(self, sentence: str, full_text: str) -> float:
        score = 0.0
        word_count = len(sentence.split())
        if 10 <= word_count <= 30:
            score += 1.0
        elif word_count < 5:
            score -= 1.0
        sentences = self.split_into_sentences(full_text)
        try:
            position = sentences.index(sentence)
            if position < 3:
                score += 0.5
        except ValueError:
            pass
        important_words = ['said', 'announced', 'reported', 'according', 'new', 'first']
        for w in important_words:
            if w in sentence.lower():
                score += 0.3
        if re.search(r'\d+', sentence):
            score += 0.2
        proper_nouns = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', sentence)
        score += len(proper_nouns) * 0.1
        return score


# Quick test when running file directly
if __name__ == "__main__":
    s = ArticleSummarizer(use_gpu=False)
    txt = " ".join(["This is a test sentence."] * 200)  # long repeating text
    print("Input tokens (approx):", s._token_count(txt))
    out = s.summarize(txt)
    print("SUMMARY:", out)
