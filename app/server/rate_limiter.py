import time
from collections import defaultdict, deque
from threading import Lock
from typing import Dict, Tuple, Optional, Any
from fastapi import Request, HTTPException
import logging

from ..config import settings

logger = logging.getLogger(__name__)

class SlidingWindowRateLimiter:
    """
    High-performance sliding-window in-memory rate limiter per client IP.
    Protects against crowd surges, DDOS, and GPU resource starvation.
    """
    def __init__(self, cleanup_interval: float = 300.0):
        # Maps (bucket, client_ip) -> deque of timestamps (float)
        self._history: Dict[Tuple[str, str], deque] = defaultdict(deque)
        self._lock = Lock()
        self._last_cleanup = time.monotonic()
        self._cleanup_interval = cleanup_interval

    @staticmethod
    def get_client_ip(request: Request) -> str:
        """Extracts client IP, respecting trusted proxy headers."""
        # 1. Check X-Forwarded-For (standard for reverse proxies)
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            # First IP in the list is the original client
            client_ip = forwarded_for.split(",")[0].strip()
            if client_ip:
                return client_ip

        # 2. Check X-Real-IP (Nginx / Cloudflare)
        real_ip = request.headers.get("x-real-ip")
        if real_ip and real_ip.strip():
            return real_ip.strip()

        # 3. Fallback to direct socket connection
        if request.client and request.client.host:
            return request.client.host

        return "127.0.0.1"

    def is_allowed(
        self,
        client_ip: str,
        bucket: str = "chat",
        limit: int = 30,
        window_seconds: float = 60.0
    ) -> Tuple[bool, int, float, float]:
        """
        Evaluates whether request from client_ip is allowed under rate limits.
        Returns:
            (allowed: bool, remaining: int, retry_after: float, reset_time: float)
        """
        now = time.monotonic()
        cutoff = now - window_seconds
        key = (bucket, client_ip)

        with self._lock:
            # Periodic cleanup of stale IP records
            if now - self._last_cleanup > self._cleanup_interval:
                self._prune_stale_records(now, window_seconds)
                self._last_cleanup = now

            timestamps = self._history[key]

            # Prune timestamps outside current window
            while timestamps and timestamps[0] < cutoff:
                timestamps.popleft()

            current_count = len(timestamps)

            if current_count >= limit:
                oldest = timestamps[0]
                retry_after = max(0.5, round((oldest + window_seconds) - now, 1))
                reset_time = round(time.time() + retry_after, 0)
                return False, 0, retry_after, reset_time

            # Allow request and record timestamp
            timestamps.append(now)
            remaining = max(0, limit - len(timestamps))
            oldest = timestamps[0]
            reset_time = round(time.time() + max(1.0, (oldest + window_seconds) - now), 0)
            return True, remaining, 0.0, reset_time

    def _prune_stale_records(self, now: float, window_seconds: float):
        """Removes inactive client entries to preserve memory."""
        cutoff = now - (window_seconds * 2)
        keys_to_delete = []
        for key, timestamps in self._history.items():
            while timestamps and timestamps[0] < cutoff:
                timestamps.popleft()
            if not timestamps:
                keys_to_delete.append(key)
        for key in keys_to_delete:
            del self._history[key]

    def reset(self):
        """Clears all tracked IP histories."""
        with self._lock:
            self._history.clear()


# Global rate limiter instance
rate_limiter = SlidingWindowRateLimiter()


def check_rate_limit(request: Request, bucket: str = "chat") -> Dict[str, Any]:
    """
    FastAPI dependency / helper function for enforcing rate limits.
    Raises HTTPException(429) if limit exceeded.
    """
    if not settings.RATE_LIMIT_ENABLED:
        return {"allowed": True, "remaining": 999, "limit": 999}

    # Determine limits per bucket from settings
    if bucket == "chat":
        limit = settings.RATE_LIMIT_CHAT_PER_MINUTE
        window = 60.0
    elif bucket == "autocomplete":
        limit = settings.RATE_LIMIT_AUTOCOMPLETE_PER_MINUTE
        window = 60.0
    elif bucket == "admin":
        limit = 15
        window = 60.0
    else:
        limit = 60
        window = 60.0

    client_ip = rate_limiter.get_client_ip(request)
    allowed, remaining, retry_after, reset_time = rate_limiter.is_allowed(
        client_ip=client_ip,
        bucket=bucket,
        limit=limit,
        window_seconds=window
    )

    headers = {
        "X-RateLimit-Limit": str(limit),
        "X-RateLimit-Remaining": str(remaining),
        "X-RateLimit-Reset": str(int(reset_time))
    }

    if not allowed:
        headers["Retry-After"] = str(int(retry_after) + 1)
        logger.warning(f"Rate limit exceeded for IP {client_ip} on bucket '{bucket}'. Retry after {retry_after}s.")
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Please wait {int(retry_after) + 1} seconds before sending another request.",
            headers=headers
        )

    return {
        "allowed": True,
        "remaining": remaining,
        "limit": limit,
        "client_ip": client_ip,
        "headers": headers
    }
