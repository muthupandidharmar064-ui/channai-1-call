"""
Minimal per-source rate limiter: blocks until at least `min_interval`
seconds have passed since the last call for that source name.
"""

import time
import threading
from collections import defaultdict


class RateLimiter:
    def __init__(self, min_interval_seconds: float):
        self.min_interval = min_interval_seconds
        self._last_call = defaultdict(float)
        self._lock = threading.Lock()

    def wait(self, source_name: str = "default"):
        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_call[source_name]
            remaining = self.min_interval - elapsed
            if remaining > 0:
                time.sleep(remaining)
            self._last_call[source_name] = time.monotonic()
