import os
import re
import gc
import json
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rank_bm25 import BM25Okapi

from ..parser.chunker import DocumentChunk
from ..ollama.client import OllamaClient

TOKEN_PATTERN = re.compile(r'\w+')

class HybridVectorStore:
    def __init__(self, cache_dir: Path):
        self.cache_dir = Path(cache_dir)
        self.chunks: List[DocumentChunk] = []
        self.chunk_texts: List[str] = []
        
        # TF-IDF Index (instant local fallback)
        self.tfidf_vectorizer: Optional[TfidfVectorizer] = None
        self.tfidf_matrix: Optional[np.ndarray] = None
        
        # BM25 Index (for exact keyword/name/time matching)
        self.bm25: Optional[BM25Okapi] = None
        self.tokenized_corpus: List[List[str]] = []
        
        # Ollama Dense Embeddings
        self.dense_embeddings: Optional[np.ndarray] = None
        self.embedding_model_used: Optional[str] = None

    def build_index(self, chunks: List[DocumentChunk]):
        """Builds both TF-IDF and BM25 indices on the given document chunks."""
        self.chunks = chunks
        self.chunk_texts = [c.full_context_text for c in chunks]

        if not self.chunk_texts:
            self.tfidf_vectorizer = None
            self.tfidf_matrix = None
            self.bm25 = None
            self.tokenized_corpus = []
            gc.collect()
            return

        # 1. Build TF-IDF (32-bit float matrix)
        self.tfidf_vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_df=0.95,
            min_df=1,
            dtype=np.float32
        )
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.chunk_texts)

        # 2. Build BM25
        self.tokenized_corpus = [self._tokenize(text) for text in self.chunk_texts]
        self.bm25 = BM25Okapi(self.tokenized_corpus)
        gc.collect()

    def _tokenize(self, text: str) -> List[str]:
        # Simple fast lowercase alphanumeric tokenizer
        import re
        return re.findall(r'\w+', text.lower())
        # Fast pre-compiled lowercase alphanumeric tokenizer
        return TOKEN_PATTERN.findall(text.lower())

    async def compute_ollama_embeddings(self, ollama_client: OllamaClient, model: str = "nomic-embed-text") -> bool:
        """Attempts to compute dense vector embeddings via remote/local Ollama."""
        if not self.chunk_texts:
            return False

        try:
            embeddings = await ollama_client.get_embeddings(self.chunk_texts, model=model)
            if embeddings and len(embeddings) == len(self.chunk_texts):
                self.dense_embeddings = np.array(embeddings, dtype=np.float32)
                self.embedding_model_used = model
                return True
        except Exception as e:
            print(f"Failed to compute Ollama dense embeddings: {e}")
        return False

    async def query(
        self,
        query_text: str,
        top_k: int = 5,
        alpha: float = 0.65,
        ollama_client: Optional[OllamaClient] = None,
        embed_model: Optional[str] = None
    ) -> List[Tuple[DocumentChunk, float, Dict[str, float]]]:
        """
        Executes hybrid search combining Dense/TF-IDF vector score + BM25 keyword score.
        Returns list of (DocumentChunk, combined_score, score_breakdown).
        """
        if not self.chunks:
            return []

        n = len(self.chunks)
        vector_scores = np.zeros(n)
        bm25_scores = np.zeros(n)
        vector_scores = np.zeros(n, dtype=np.float32)
        bm25_scores = np.zeros(n, dtype=np.float32)

        # 1. Compute BM25 scores
        if self.bm25:
            tokens = self._tokenize(query_text)
            if tokens:
                raw_bm25 = np.array(self.bm25.get_scores(tokens))
                raw_bm25 = np.array(self.bm25.get_scores(tokens), dtype=np.float32)
                # Normalize BM25 scores to [0, 1]
                max_bm = np.max(raw_bm25) if len(raw_bm25) > 0 else 0
                if max_bm > 0:
                    bm25_scores = raw_bm25 / max_bm

        # 2. Compute Vector scores (Dense if available, otherwise TF-IDF)
        dense_done = False
        if self.dense_embeddings is not None and ollama_client and embed_model:
            try:
                q_emb = await ollama_client.get_embeddings([query_text], model=embed_model)
                if q_emb and len(q_emb) > 0:
                    q_vec = np.array(q_emb[0], dtype=np.float32).reshape(1, -1)
                    sims = cosine_similarity(q_vec, self.dense_embeddings)[0]
                    # Map cosine [-1, 1] to [0, 1]
                    vector_scores = np.clip((sims + 1.0) / 2.0, 0, 1)
                    dense_done = True
            except Exception:
                pass

        if not dense_done and self.tfidf_vectorizer is not None and self.tfidf_matrix is not None:
            q_tfidf = self.tfidf_vectorizer.transform([query_text])
            sims = cosine_similarity(q_tfidf, self.tfidf_matrix)[0]
            vector_scores = np.clip(sims, 0, 1)

        # 3. Combine Hybrid Scores
        # combined = alpha * vector_score + (1 - alpha) * bm25_score
        combined_scores = alpha * vector_scores + (1.0 - alpha) * bm25_scores

        # Rank indices
        top_indices = np.argsort(combined_scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = float(combined_scores[idx])
            results.append((
                self.chunks[idx],
                score,
                {
                    "vector_score": float(vector_scores[idx]),
                    "bm25_score": float(bm25_scores[idx]),
                    "combined_score": score
                }
            ))

        return results
