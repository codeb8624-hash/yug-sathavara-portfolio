"""Small in-process sliding-window limiter for a single API instance.

Keys are HMAC hashes, never raw IP addresses. A production multi-instance
deployment should replace this with a shared store such as Redis.
"""

from __future__ import annotations

import threading
import time
from collections import deque
from typing import Callable


class SlidingWindowRateLimiter:
    def __init__(self, clock: Callable[[], float] | None = None) -> None:
        self._clock = clock or time.monotonic
        self._events: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str, limit: int, window_seconds: int) -> int | None:
        """Return ``None`` when allowed, or retry-after seconds when limited."""
        now = self._clock()
        cutoff = now - window_seconds
        with self._lock:
            events = self._events.setdefault(key, deque())
            while events and events[0] <= cutoff:
                events.popleft()
            if len(events) >= limit:
                retry_after = max(1, int(window_seconds - (now - events[0])) + 1)
                return retry_after
            events.append(now)
            return None

    def reset(self) -> None:
        with self._lock:
            self._events.clear()
