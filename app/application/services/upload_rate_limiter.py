from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Deque
from threading import Lock
from time import monotonic

from app.core.exceptions import RateLimitExceededError


class UploadRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._requests_by_ip: dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check_limit(self, client_ip: str) -> None:
        current_time = monotonic()
        with self._lock:
            request_times = self._requests_by_ip[client_ip]
            while request_times and current_time - request_times[0] >= self._window_seconds:
                request_times.popleft()
            if len(request_times) >= self._max_requests:
                raise RateLimitExceededError()
            request_times.append(current_time)
