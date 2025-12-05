# backend/clustering.py
"""
Article Clustering Module
Groups articles about the same event using embeddings and clustering algorithms
"""

import logging
from typing import List, Dict, Optional

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import DBSCAN
from sklearn.metrics.pairwise import cosine_similarity
import hashlib

logger = logging.getLogger(__name__)


class ArticleClusterer:
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        eps: float = 0.3,
        min_samples: int = 2,
        similarity_threshold: float = 0.7,
    ):
        """
        params:
          model_name: sentence-transformers model id
          eps: DBSCAN eps (cosine distance)
          min_samples: DBSCAN min samples
          similarity_threshold: dedupe threshold on cosine similarity (0..1)
        """
        self.model_name = model_name
        self.eps = eps
        self.min_samples = min_samples
        self.similarity_threshold = similarity_threshold

        # load model lazily if heavy
        self.model: Optional[SentenceTransformer] = None
        self._ensure_model()

    def _ensure_model(self):
        if self.model is None:
            try:
                logger.info("Loading SentenceTransformer model: %s", self.model_name)
                # explicit convert_to_numpy when encoding
                self.model = SentenceTransformer(self.model_name)
            except Exception as e:
                logger.exception("Failed to load SentenceTransformer: %s", e)
                raise

    def cluster_articles(self, articles: List[Dict]) -> Dict[str, List[Dict]]:
        if not articles:
            return {}

        unique_articles = self.deduplicate(articles)
        logger.debug("After deduplication: %d unique articles", len(unique_articles))

        if len(unique_articles) == 0:
            return {}

        if len(unique_articles) == 1:
            cluster_id = self.generate_cluster_id(unique_articles[0])
            return {cluster_id: unique_articles}

        embeddings = self.generate_embeddings(unique_articles)  # shape (n, d)

        # Use DBSCAN with cosine metric directly on embeddings
        # Note: DBSCAN interprets eps as the maximum distance; for cosine metric,
        # distance = 1 - cosine_similarity, so eps should be tuned accordingly.
        db = DBSCAN(eps=self.eps, min_samples=self.min_samples, metric="cosine")
        labels = db.fit_predict(embeddings)

        clustered_articles: Dict[str, List[Dict]] = {}
        for idx, label in enumerate(labels):
            if label == -1:
                # treat as singleton cluster, ID based on hash
                cluster_id = self.generate_cluster_id(unique_articles[idx])
            else:
                cluster_id = f"cluster_{label}"

            clustered_articles.setdefault(cluster_id, []).append(unique_articles[idx])

        logger.info("Created %d clusters", len(clustered_articles))
        return clustered_articles

    def deduplicate(self, articles: List[Dict]) -> List[Dict]:
        """Two-phase deduplication: exact URL, then high-similarity content"""
        if not articles:
            return []

        unique_by_url = []
        seen_urls = set()
        for a in articles:
            url = a.get("url", "").strip()
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_by_url.append(a)

        if len(unique_by_url) < 2:
            return unique_by_url

        embeddings = self.generate_embeddings(unique_by_url)
        # ensure numpy
        embeddings = np.asarray(embeddings)
        sim = cosine_similarity(embeddings)

        keep_indices = set(range(len(unique_by_url)))
        n = len(unique_by_url)
        for i in range(n):
            if i not in keep_indices:
                continue
            for j in range(i + 1, n):
                if j not in keep_indices:
                    continue
                if sim[i, j] > self.similarity_threshold:
                    # discard the shorter article (keep the longer)
                    len_i = len(unique_by_url[i].get("content", "") or "")
                    len_j = len(unique_by_url[j].get("content", "") or "")
                    if len_i >= len_j:
                        keep_indices.discard(j)
                    else:
                        keep_indices.discard(i)
                        break

        return [unique_by_url[i] for i in sorted(keep_indices)]

    def generate_embeddings(self, articles: List[Dict]) -> np.ndarray:
        """Create embeddings (numpy array) for given articles"""
        self._ensure_model()
        texts = []
        for a in articles:
            title = (a.get("title") or "").strip()
            content = (a.get("content") or "")[:500]  # first 500 chars
            texts.append(f"{title}. {content}")

        try:
            embeddings = self.model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        except TypeError:
            # older versions might not have convert_to_numpy param
            embeddings = np.array(self.model.encode(texts, show_progress_bar=False))
        embeddings = np.asarray(embeddings, dtype=float)
        # normalize to unit vectors for cosine-based distance
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        embeddings = embeddings / norms
        return embeddings

    def dbscan_clustering(self, embeddings: np.ndarray) -> np.ndarray:
        """Legacy: keep if you ever want precomputed distances"""
        sim = cosine_similarity(embeddings)
        dist = 1.0 - sim
        db = DBSCAN(eps=self.eps, min_samples=self.min_samples, metric="precomputed")
        labels = db.fit_predict(dist)
        return labels

    def generate_cluster_id(self, article: Dict) -> str:
        title = (article.get("title") or "").strip()
        h = hashlib.md5(title.encode("utf-8"))
        return f"cluster_{h.hexdigest()[:8]}"

    def get_representative_article(self, articles: List[Dict]) -> Dict:
        if not articles:
            return None
        if len(articles) == 1:
            return articles[0]

        embeddings = self.generate_embeddings(articles)
        centroid = np.mean(embeddings, axis=0)
        sims = cosine_similarity([centroid], embeddings)[0]
        best = int(np.argmax(sims))
        return articles[best]


# quick local test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    clusterer = ArticleClusterer()
    sample = [
        {"title": "Climate Summit Begins", "content": "Leaders discuss climate policy", "url": "a"},
        {"title": "Global Climate Summit Opens", "content": "International climate summit", "url": "b"},
        {"title": "Random Tech News", "content": "A new gadget released", "url": "c"},
    ]
    clusters = clusterer.cluster_articles(sample)
    print("Clusters:", clusters)
