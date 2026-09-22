import re
from typing import List, Dict, Any, Optional, Set, Tuple
from pathlib import Path

from ..config import settings
from ..parser.obsidian_loader import ObsidianVaultLoader, ObsidianNote
from ..parser.graph_builder import KnowledgeGraphBuilder
from ..parser.chunker import MarkdownChunker, DocumentChunk
from .vector_store import HybridVectorStore
from .guardrails import GuardrailsManager
from ..ollama.client import OllamaClient

class RetrievalResult:
    def __init__(
        self,
        context_str: str,
        graph_context_str: str,
        citations: List[Dict[str, Any]],
        chunks: List[DocumentChunk],
        connected_notes: List[Dict[str, Any]]
    ):
        self.context_str = context_str
        self.graph_context_str = graph_context_str
        self.citations = citations
        self.chunks = chunks
        self.connected_notes = connected_notes

class HybridRetrieverEngine:
    def __init__(self, vault_path: Path, cache_dir: Path):
        self.vault_path = Path(vault_path)
        self.cache_dir = Path(cache_dir)
        
        self.loader = ObsidianVaultLoader(self.vault_path)
        self.graph_builder = KnowledgeGraphBuilder()
        self.chunker = MarkdownChunker()
        self.vector_store = HybridVectorStore(self.cache_dir)
        self.guardrails = GuardrailsManager(strict_mode=settings.STRICT_COLLEGE_GUARDRAIL)
        
        self.all_notes: Dict[str, ObsidianNote] = {}
        self.all_chunks: List[DocumentChunk] = []
        self.is_indexed: bool = False

    def reindex(self) -> Dict[str, Any]:
        """Scans the Obsidian vault, parses links & frontmatter, builds graph & hybrid index."""
        # 1. Parse vault notes
        self.all_notes = self.loader.scan_and_load()
        
        # 2. Build link graph
        self.graph_builder.build_graph(self.loader)
        
        # 3. Chunk notes
        self.all_chunks = self.chunker.chunk_notes(self.all_notes)
        
        # 4. Build vector and BM25 index
        self.vector_store.build_index(self.all_chunks, default_model=settings.OLLAMA_EMBED_MODEL)
        
        self.is_indexed = True
        return self.get_stats()

    async def ensure_dense_embeddings(self, ollama_client: OllamaClient, model: Optional[str] = None) -> bool:
        """Asynchronously precomputes dense embeddings using pooled Ollama connection."""
        target_model = model or settings.OLLAMA_EMBED_MODEL
        return await self.vector_store.compute_ollama_embeddings(ollama_client, model=target_model)

    def get_stats(self) -> Dict[str, Any]:
        """Returns statistics on the indexed vault and knowledge graph."""
        graph_data = self.graph_builder.export_d3_graph()
        return {
            "total_notes": len(self.all_notes),
            "total_chunks": len(self.all_chunks),
            "total_links": graph_data["stats"]["total_links"],
            "categories": graph_data["stats"]["categories"],
            "is_indexed": self.is_indexed,
            "dense_indexed": self.vector_store.dense_embeddings is not None,
            "embedding_model": self.vector_store.embedding_model_used or "tf-idf",
            "vault_path": str(self.vault_path)
        }

    @staticmethod
    def _normalize_query(query: str) -> str:
        """Normalizes common college domain misspellings and synonyms."""
        q = query
        replacements = [
            (r'\bprinciple\b', 'principal'),
            (r'\bprinciples\b', 'principals'),
            (r'\binaugration\b', 'inauguration'),
            (r'\binaugaration\b', 'inauguration'),
            (r'\binaguration\b', 'inauguration'),
            (r'\bdignitories\b', 'dignitaries'),
            (r'\bschedual\b', 'schedule'),
            (r'\bcollage\b', 'college'),
            (r'\bcollages\b', 'colleges'),
            (r'\bclg\b', 'college'),
            (r'\bsardhaya\b', 'sahrdaya'),
            (r'\bsahridaya\b', 'sahrdaya'),
            (r'\bhackthon\b', 'hackathon'),
            (r'\bhackethon\b', 'hackathon'),
            (r'\bsustanability\b', 'sustainability'),
            (r'\bsustainablity\b', 'sustainability'),
            (r'\bswimmin\b', 'swimming'),
            (r'\bvollyball\b', 'volleyball'),
            (r'\btenis\b', 'tennis'),
        ]
        for pattern, repl in replacements:
            q = re.sub(pattern, repl, q, flags=re.IGNORECASE)

        # Temporal / current session intent expansion:
        # If user asks what is happening right now, currently running, or active sessions,
        # augment search terms with schedule and agenda keywords to retrieve event timelines.
        temporal_match = re.search(
            r'\b(?:happening\s+now|happening\s+right\s+now|running\s+now|currently\s+running|right\s+now|currently|what\s+is\s+on\s+now|active\s+session|live\s+session|what\'?s\s+happening|what\s+is\s+happening|ongoing\s+session|current\s+session)\b',
            q,
            re.IGNORECASE
        )
        if temporal_match and not re.search(r'\b(?:schedule|agenda|program)\b', q, re.IGNORECASE):
            q = f"{q} program schedule agenda events"

        return q

    async def retrieve_context(
        self,
        query: str,
        top_k: int = 5,
        alpha: float = 0.65,
        graph_depth: int = 1,
        ollama_client: Optional[OllamaClient] = None,
        embed_model: Optional[str] = None
    ) -> RetrievalResult:
        """
        Performs hybrid retrieval:
        1. Hybrid Search (Vector + BM25) for top chunks
        2. Knowledge Graph expansion to find 1-hop connected notes
        3. Formats enriched prompt context and structured citations
        """
        if not self.is_indexed:
            self.reindex()

        # Step 0: Query Normalization
        search_query = self._normalize_query(query)
        target_embed_model = embed_model or settings.OLLAMA_EMBED_MODEL

        # Step 1: Hybrid Search
        results = await self.vector_store.query(
            query_text=search_query,
            top_k=top_k,
            alpha=alpha,
            ollama_client=ollama_client,
            embed_model=target_embed_model
        )

        matched_chunks: List[DocumentChunk] = []
        citations: List[Dict[str, Any]] = []
        source_note_paths: Set[str] = set()

        context_blocks = []
        for i, (chunk, score, breakdown) in enumerate(results):
            if score < settings.MIN_SIMILARITY_SCORE and len(context_blocks) >= 2:
                # Discard low-similarity trailing chunks if we already have some strong context
                continue

            matched_chunks.append(chunk)
            source_note_paths.add(chunk.note_rel_path)

            context_blocks.append(
                f"[Source Document: {chunk.note_title} | Section: {chunk.heading_path}]\n"
                f"{chunk.content}\n"
            )

            citations.append({
                "source_id": f"ref_{i+1}",
                "note_title": chunk.note_title,
                "rel_path": chunk.note_rel_path,
                "section": chunk.section_title,
                "heading_path": chunk.heading_path,
                "score": round(score, 3),
                "preview": chunk.content[:160] + ("..." if len(chunk.content) > 160 else ""),
                "tags": chunk.tags
            })

        context_str = "\n---\n".join(context_blocks) if context_blocks else "No direct matching records found."

        # Step 2: Graph Context Expansion
        # Find neighboring notes linked in the Obsidian graph (capped to top 5 to keep prompt clean and focused)
        connected_note_paths = self.graph_builder.get_connected_notes(list(source_note_paths), depth=graph_depth)
        connected_info: List[Dict[str, Any]] = []
        graph_blocks = []

        for c_path in connected_note_paths:
            if c_path not in source_note_paths and c_path in self.all_notes:
                c_note = self.all_notes[c_path]
                connected_info.append({
                    "title": c_note.title,
                    "rel_path": c_path,
                    "tags": c_note.tags,
                    "preview": c_note.content[:140]
                })
                if len(graph_blocks) < 5:
                    graph_blocks.append(f"- [[{c_note.title}]] ({c_path})")

        graph_context_str = "\n".join(graph_blocks)

        return RetrievalResult(
            context_str=context_str,
            graph_context_str=graph_context_str,
            citations=citations,
            chunks=matched_chunks,
            connected_notes=connected_info
        )
