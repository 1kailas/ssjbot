import asyncio
import time
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from contextlib import asynccontextmanager

from ..config import settings

logger = logging.getLogger(__name__)

class QueueFullException(Exception):
    """Raised when the inference queue has reached maximum depth."""
    pass

class QueueTimeoutException(Exception):
    """Raised when waiting in queue exceeds maximum timeout."""
    pass

@dataclass
class _Waiter:
    req_id: str
    event: asyncio.Event
    enqueued_at: float
    cancelled: bool = False

class QueueSlot:
    """Represents an acquired or waiting inference slot."""
    def __init__(self, manager: "InferenceQueueManager", req_id: str, queued: bool, waiter: Optional[_Waiter] = None):
        self.manager = manager
        self.req_id = req_id
        self.queued = queued
        self.waiter = waiter
        self.acquired_at = time.time() if not queued else None
        self._released = False

    @property
    def position(self) -> int:
        if not self.queued or not self.waiter:
            return 0
        return self.manager.get_position(self.req_id)

    @property
    def estimated_wait_s(self) -> int:
        pos = self.position
        if pos <= 0:
            return 0
        avg_t = self.manager.avg_inference_time
        concurrency = max(1, self.manager.max_concurrent)
        return max(1, round(pos * (avg_t / concurrency)))

    async def wait_for_turn(self):
        """Awaits until slot is granted by the manager or times out."""
        if not self.queued or not self.waiter:
            return

        timeout = self.manager.queue_timeout
        try:
            await asyncio.wait_for(self.waiter.event.wait(), timeout=timeout)
            self.queued = False
            self.acquired_at = time.time()
        except asyncio.TimeoutError:
            self.manager.cancel_waiter(self.req_id)
            raise QueueTimeoutException(
                f"Queue wait timeout exceeded ({int(timeout)}s). Server is processing heavy crowd traffic."
            )
        except asyncio.CancelledError:
            self.manager.cancel_waiter(self.req_id)
            raise

    def release(self):
        """Releases the slot back to the manager."""
        if self._released:
            return
        self._released = True
        duration = (time.time() - self.acquired_at) if self.acquired_at else 0.0
        self.manager.release_slot(self.req_id, duration)


class InferenceQueueManager:
    """
    FIFO Async Queue & Concurrency Controller for LLM GPU Inference.
    Features:
    1. Bounds simultaneous GPU generations to prevent VRAM thrashing.
    2. FIFO waiting queue with real-time position reporting.
    3. Rejects overload with 503 when queue depth exceeds threshold.
    4. Auto-cancels waiters if client disconnects.
    5. Adaptive wait time estimation.
    """
    def __init__(
        self,
        max_concurrent: Optional[int] = None,
        max_queue_depth: Optional[int] = None,
        queue_timeout: Optional[float] = None
    ):
        self._max_concurrent = max_concurrent
        self._max_queue_depth = max_queue_depth
        self._queue_timeout = queue_timeout

        self._active_count = 0
        self._waiters: List[_Waiter] = []
        self._lock = asyncio.Lock()

        # Telemetry
        self._total_processed = 0
        self._total_queued = 0
        self._avg_inference_time = 3.5  # initial estimate in seconds

    @property
    def max_concurrent(self) -> int:
        return self._max_concurrent or getattr(settings, "QUEUE_MAX_CONCURRENT", getattr(settings, "OLLAMA_MAX_CONCURRENCY", 8))

    @property
    def max_queue_depth(self) -> int:
        return self._max_queue_depth or getattr(settings, "QUEUE_MAX_DEPTH", 30)

    @property
    def queue_timeout(self) -> float:
        return self._queue_timeout or getattr(settings, "QUEUE_TIMEOUT_SECONDS", 45.0)

    @property
    def avg_inference_time(self) -> float:
        return self._avg_inference_time

    def get_position(self, req_id: str) -> int:
        """Returns 1-based position of waiter in queue."""
        pos = 1
        for w in self._waiters:
            if not w.cancelled:
                if w.req_id == req_id:
                    return pos
                pos += 1
        return 0

    @asynccontextmanager
    async def acquire_slot(self, req_id: str):
        """
        Context manager to acquire an inference slot.
        Yields a QueueSlot. If slot.queued is True, caller can yield queue position
        and then call await slot.wait_for_turn().
        """
        waiter = None
        queued = False

        async with self._lock:
            if self._active_count < self.max_concurrent:
                # Capacity available immediately
                self._active_count += 1
                queued = False
            else:
                # Must queue
                active_waiters = [w for w in self._waiters if not w.cancelled]
                if len(active_waiters) >= self.max_queue_depth:
                    raise QueueFullException(
                        "All inference channels are busy and the request queue is at peak capacity. Please retry shortly."
                    )

                waiter = _Waiter(
                    req_id=req_id,
                    event=asyncio.Event(),
                    enqueued_at=time.time()
                )
                self._waiters.append(waiter)
                queued = True
                self._total_queued += 1

        slot = QueueSlot(self, req_id, queued, waiter)
        try:
            yield slot
        finally:
            slot.release()

    def cancel_waiter(self, req_id: str):
        """Cancels a waiter if it disconnects or times out."""
        for w in self._waiters:
            if w.req_id == req_id:
                w.cancelled = True
                break
        self._cleanup_cancelled_waiters()

    def _cleanup_cancelled_waiters(self):
        self._waiters = [w for w in self._waiters if not w.cancelled]

    def release_slot(self, req_id: str, duration_s: float):
        """Releases slot and wakes up next pending waiter."""
        if duration_s > 0.1:
            # Update exponential moving average of inference duration (alpha = 0.2)
            self._avg_inference_time = round(0.8 * self._avg_inference_time + 0.2 * duration_s, 2)

        self._total_processed += 1

        # Check for waiting requests
        next_waiter = None
        while self._waiters:
            w = self._waiters.pop(0)
            if not w.cancelled:
                next_waiter = w
                break

        if next_waiter:
            # Transfer the active slot to the next waiter without decrementing
            next_waiter.event.set()
        else:
            # No waiters left; decrement active count
            self._active_count = max(0, self._active_count - 1)

    def get_stats(self) -> Dict[str, Any]:
        """Returns queue telemetry for system monitoring."""
        active_waiters = len([w for w in self._waiters if not w.cancelled])
        return {
            "active_inferences": self._active_count,
            "queued_requests": active_waiters,
            "max_concurrency": self.max_concurrent,
            "max_queue_depth": self.max_queue_depth,
            "queue_timeout_seconds": self.queue_timeout,
            "avg_inference_duration_s": self._avg_inference_time,
            "total_processed": self._total_processed,
            "total_queued": self._total_queued
        }


# Global inference queue manager instance
inference_queue = InferenceQueueManager()
