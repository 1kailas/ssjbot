import os
import re
import gc
import json
import hashlib
import tempfile
import logging
import numpy as np

logger = logging.getLogger(__name__)
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity
from rank_bm25 import BM25Okapi

from ..parser.chunker import DocumentChunk
from ..ollama.client import OllamaClient

TOKEN_PATTERN = re.compile(r'\w+')

class HybridVectorStore:
    def __init__(self, cache_dir: Path):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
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
        self.embeddings_cache_file = self.cache_dir / "dense_embeddings.npz"

    def _compute_corpus_hash(self, model: str = "nomic-embed-text") -> str:
        """Computes MD5 fingerprint of all chunk texts and embedding model."""
        hasher = hashlib.md5()
        hasher.update(model.encode("utf-8"))
        for text in self.chunk_texts:
            hasher.update(text.encode("utf-8"))
        return hasher.hexdigest()

    def _load_cached_embeddings(self, model: str = "nomic-embed-text") -> bool:
        """Attempts to load precomputed embeddings from disk if corpus hash matches."""
        if not self.embeddings_cache_file.exists() or not self.chunk_texts:
            return False

        try:
            expected_hash = self._compute_corpus_hash(model)
            with np.load(self.embeddings_cache_file, allow_pickle=True) as data:
                cached_hash = str(data.get("corpus_hash", ""))
                cached_model = str(data.get("model", ""))
                cached_embs = data.get("embeddings")

                if (
                    cached_hash == expected_hash
                    and cached_model == model
                    and cached_embs is not None
                    and len(cached_embs) == len(self.chunk_texts)
                ):
                    self.dense_embeddings = cached_embs.astype(np.float32)
                    self.embedding_model_used = model
                    logger.info(f"Loaded {len(self.dense_embeddings)} dense embeddings from disk cache ({model}).")
                    return True
        except Exception as e:
            logger.warning(f"Could not load dense embeddings cache: {e}")
        return False

    def build_index(self, chunks: List[DocumentChunk], default_model: str = "nomic-embed-text"):
        """Builds TF-IDF, BM25, and attempts to load cached dense embeddings."""
        self.chunks = chunks
        self.chunk_texts = [c.full_context_text for c in chunks]

        if not self.chunk_texts:
            self.tfidf_vectorizer = None
            self.tfidf_matrix = None
            self.bm25 = None
            self.tokenized_corpus = []
            self.dense_embeddings = None
            gc.collect()
            return

        # 1. Build TF-IDF (32-bit float matrix)
        self.tfidf_vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
            stop_words="english",
            max_df=0.95,
            min_df=1,
            dtype=np.float32
        )
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.chunk_texts)

        # 2. Build BM25
        self.tokenized_corpus = [self._tokenize(text) for text in self.chunk_texts]
        self.bm25 = BM25Okapi(self.tokenized_corpus)

        # 3. Check for valid cached dense embeddings on disk
        self._load_cached_embeddings(model=default_model)
        gc.collect()

    def _tokenize(self, text: str) -> List[str]:
        tokens = TOKEN_PATTERN.findall(text.lower())
        filtered = [t for t in tokens if t not in ENGLISH_STOP_WORDS]
        return filtered if filtered else tokens

    async def compute_ollama_embeddings(self, ollama_client: OllamaClient, model: str = "nomic-embed-text") -> bool:
        """Computes dense embeddings in batches of 32 and saves to disk cache."""
        if not self.chunk_texts:
            return False

        # If already loaded and valid, skip network calls
        if self.dense_embeddings is not None and self.embedding_model_used == model:
            if len(self.dense_embeddings) == len(self.chunk_texts):
                return True

        # Try disk cache first
        if self._load_cached_embeddings(model=model):
            return True

        try:
            batch_size = 32
            all_embeddings = []
            total = len(self.chunk_texts)

            for i in range(0, total, batch_size):
                batch = self.chunk_texts[i:i + batch_size]
                emb = await ollama_client.get_embeddings(batch, model=model)
                if not emb:
                    logger.warning(f"Batch embedding failed at index {i}/{total}")
                    return False
                all_embeddings.extend(emb)

            if len(all_embeddings) == total:
                self.dense_embeddings = np.array(all_embeddings, dtype=np.float32)
                self.embedding_model_used = model
                corpus_hash = self._compute_corpus_hash(model)

                # Persist to disk cache
                try:
                    # Atomic write: save to temp file first, then rename
                    fd, tmp_path = tempfile.mkstemp(dir=str(self.cache_dir), suffix='.npz')
                    os.close(fd)
                    np.savez_compressed(
                        tmp_path,
                        embeddings=self.dense_embeddings,
                        corpus_hash=corpus_hash,
                        model=model
                    )
                    os.replace(tmp_path, str(self.embeddings_cache_file))
                    logger.info(f"Saved {total} dense embeddings to {self.embeddings_cache_file}")
                except Exception as save_err:
                    logger.error(f"Failed to persist dense embeddings cache: {save_err}")
                    # Clean up temp file if it exists
                    try:
                        os.unlink(tmp_path)
                    except OSError:
                        pass

                return True
        except Exception as e:
            logger.error(f"Failed to compute Ollama dense embeddings: {e}")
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
        vector_scores = np.zeros(n, dtype=np.float32)
        bm25_scores = np.zeros(n, dtype=np.float32)

        # 1. Compute BM25 scores
        if self.bm25:
            tokens = self._tokenize(query_text)
            if tokens:
                raw_bm25 = np.array(self.bm25.get_scores(tokens), dtype=np.float32)
                # Normalize BM25 scores to [0, 1]
                max_bm = np.max(raw_bm25) if len(raw_bm25) > 0 else 0
                if max_bm > 0:
                    bm25_scores = raw_bm25 / max_bm

        # 2. Compute Vector scores (Dense if available, otherwise TF-IDF)
        dense_done = False
        target_model = embed_model or self.embedding_model_used or "nomic-embed-text"
        if self.dense_embeddings is not None and ollama_client:
            try:
                q_emb = await ollama_client.get_embeddings([query_text], model=target_model)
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
        combined_scores = alpha * vector_scores + (1.0 - alpha) * bm25_scores

        # Rank top indices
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
                    "combined_score": score,
                    "is_dense": dense_done
                }
            ))

        return results

