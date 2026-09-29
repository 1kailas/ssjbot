import re
import time
from collections import OrderedDict
from typing import Optional, Dict, Any, List, Tuple
from threading import Lock

class CachedResponse:
    __slots__ = ("response_text", "citations", "graph_notes", "created_at", "hits")
    
    def __init__(
        self,
        response_text: str,
        citations: List[Dict[str, Any]],
        graph_notes: List[Dict[str, Any]],
        created_at: float
    ):
        self.response_text = response_text
        self.citations = citations
        self.graph_notes = graph_notes
        self.created_at = created_at
        self.hits = 0


TIME_SENSITIVE_PATTERNS = [
    # Asking for current clock time
    re.compile(r'\b(?:what\s+(?:is\s+the\s+)?time\s+is\s+it|what\s+is\s+the\s+time|what\'?s\s+the\s+time|current\s+time|time\s+right\s+now|time\s+now|clock\s+time)\b', re.IGNORECASE),
    # Asking for today's date or current day of week
    re.compile(r'\b(?:today\'?s?\s+date|date\s+today|what\s+is\s+today|what\s+day\s+is\s+(?:it\s+)?today|what\s+date\s+is\s+it|is\s+today\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b', re.IGNORECASE),
    # Asking about what is actively happening / running right now
    re.compile(r'\b(?:right\s+now|happening\s+now|running\s+now|currently\s+running|happening\s+right\s+now|running\s+right\s+now|active\s+now|live\s+now|ongoing\s+now|going\s+on\s+right\s+now)\b', re.IGNORECASE),
    re.compile(r'\b(?:what\s+is\s+happening|what\'?s\s+happening|what\s+is\s+currently\s+running|what\s+session\s+is\s+on|is\s+the\s+event\s+running|is\s+it\s+running\s+now)\b', re.IGNORECASE),
    # Countdown / relative time remaining
    re.compile(r'\b(?:how\s+many\s+days\s+(?:left|until|to|remaining)|how\s+much\s+time\s+(?:left|until|remaining))\b', re.IGNORECASE),
    # Inquiries about event registration, booking, tickets, passes, deadlines, and attending
    re.compile(r'\b(?:register|registration|registrations|ticket|tickets|pass|passes|book|booking|attend|attending|participate|participating|coupon|coupons|earlybird|deadline)\b', re.IGNORECASE),
]


def is_time_sensitive(query: str) -> bool:
    """Checks whether the query requires live real-time clock evaluation."""
    for pattern in TIME_SENSITIVE_PATTERNS:
        if pattern.search(query):
            return True
    return False


class ResponseCache:
    """
    Thread-safe, high-speed in-memory LRU cache for frequent crowd queries.
    Dramatically accelerates response times (<10ms) and eliminates redundant
    LLM computation for repetitive festival and campus queries.
    """
    def __init__(self, max_size: int = 500, ttl_seconds: float = 7200.0):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self._cache: OrderedDict[str, CachedResponse] = OrderedDict()
        self._lock = Lock()
        self._hits = 0
        self._misses = 0

    @staticmethod
    def normalize_query(query: str) -> str:
        """
        Normalizes query strings by lowercasing, stripping punctuation,
        collapsing extra whitespace, and mapping common shorthand variations.
        """
        # Lowercase and strip
        text = query.lower().strip()
        # Remove punctuation except alphanumeric and spaces
        text = re.sub(r'[^\w\s]', '', text)
        # Collapse whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _make_key(self, query: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        norm_query = self.normalize_query(query)
        # For first-turn questions (most frequent from crowds), key purely on the normalized query
        # If there is deep history, include the last assistant message preview to differentiate context
        if history and len(history) > 0:
            last_context = history[-1].get("content", "")[:30]
            norm_context = self.normalize_query(last_context)
            return f"{norm_context}::{norm_query}"
        return norm_query

    def get(self, query: str, history: Optional[List[Dict[str, str]]] = None) -> Optional[CachedResponse]:
        """Retrieves a cached response if valid and not expired."""
        # Always evaluate live real-time queries fresh using the internal clock
        if is_time_sensitive(query):
            return None

        key = self._make_key(query, history)
        now = time.time()

        with self._lock:
            if key not in self._cache:
                self._misses += 1
                return None

            entry = self._cache[key]

            # Check expiration
            if now - entry.created_at > self.ttl_seconds:
                del self._cache[key]
                self._misses += 1
                return None

            # Move to end (most recently used)
            self._cache.move_to_end(key)
            entry.hits += 1
            self._hits += 1
            return entry

    def set(
        self,
        query: str,
        response_text: str,
        citations: List[Dict[str, Any]],
        graph_notes: List[Dict[str, Any]],
        history: Optional[List[Dict[str, str]]] = None
    ) -> None:
        """Stores a generated response in the LRU cache."""
        if not query or not response_text or is_time_sensitive(query):
            return

        # Do not cache error responses, fallback notices, or negative refusal responses
        lower_resp = response_text.lower()
        if (
            response_text.strip().startswith("⚠️")
            or "generation error:" in lower_resp
            or "notice:" in lower_resp
            or "experiencing a brief" in lower_resp
            or "not present in the current" in lower_resp
            or "not found in the current" in lower_resp
            or "no direct matching" in lower_resp
            or "no information" in lower_resp
        ):
            return

        key = self._make_key(query, history)
        now = time.time()

        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            else:
                if len(self._cache) >= self.max_size:
                    # Evict oldest entry (LRU)
                    self._cache.popitem(last=False)

            self._cache[key] = CachedResponse(
                response_text=response_text,
                citations=citations,
                graph_notes=graph_notes,
                created_at=now
            )

    def clear(self) -> None:
        """Clears all cached entries (e.g. after vault reindexing)."""
        with self._lock:
            self._cache.clear()

    def get_stats(self) -> Dict[str, Any]:
        """Returns cache telemetry and hit ratio."""
        with self._lock:
            total_requests = self._hits + self._misses
            hit_ratio = round((self._hits / total_requests) * 100, 1) if total_requests > 0 else 0.0
            return {
                "total_cached_entries": len(self._cache),
                "max_size": self.max_size,
                "hits": self._hits,
                "misses": self._misses,
                "hit_ratio_percent": hit_ratio,
                "ttl_seconds": self.ttl_seconds
            }

