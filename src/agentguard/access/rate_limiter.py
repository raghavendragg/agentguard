"""Lightweight sliding-window request rate limiter."""

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from math import ceil
from threading import Lock
from time import monotonic


@dataclass(frozen=True, slots=True)
class RateLimitDecision:
    """Result of a rate-limit evaluation."""

    allowed: bool
    remaining: int
    retry_after: int = 0


class SlidingWindowRateLimiter:
    """Thread-safe, single-process sliding-window limiter."""

    def __init__(
        self,
        max_requests: int,
        window_seconds: int,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        if max_requests < 1:
            raise ValueError("max_requests must be positive")

        if window_seconds < 1:
            raise ValueError("window_seconds must be positive")

        self.max_requests = max_requests
        self.window_seconds = window_seconds

        self._clock = clock
        self._requests: deque[float] = deque()
        self._lock = Lock()

    def check(self) -> RateLimitDecision:
        """Reserve one request slot if capacity is available."""

        with self._lock:
            now = self._clock()

            cutoff = now - self.window_seconds

            # Remove requests outside the active window.
            while self._requests and self._requests[0] <= cutoff:
                self._requests.popleft()

            if len(self._requests) >= self.max_requests:
                retry_after = max(
                    1,
                    ceil(self._requests[0] + self.window_seconds - now),
                )

                return RateLimitDecision(
                    allowed=False,
                    remaining=0,
                    retry_after=retry_after,
                )

            self._requests.append(now)

            return RateLimitDecision(
                allowed=True,
                remaining=(self.max_requests - len(self._requests)),
            )
