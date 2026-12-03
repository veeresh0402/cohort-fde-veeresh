"""Rate-limit strategies used by external fetchers."""

from __future__ import annotations

import asyncio
import time
from abc import ABC, abstractmethod


class RateLimitStrategy(ABC):
    @abstractmethod
    async def acquire(self) -> None:
        """Wait until a request is permitted."""

    @abstractmethod
    def release(self) -> None:
        """Release any concurrency permit held by the request."""


class SemaphoreStrategy(RateLimitStrategy):
    def __init__(self, max_concurrent: int = 10) -> None:
        if max_concurrent < 1:
            raise ValueError("max_concurrent must be positive")
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def acquire(self) -> None:
        await self.semaphore.acquire()

    def release(self) -> None:
        self.semaphore.release()


class TokenBucketStrategy(RateLimitStrategy):
    """Lock-protected token bucket safe for concurrent coroutines."""

    def __init__(self, rate: int, per: float) -> None:
        if rate < 1 or per <= 0:
            raise ValueError("rate and per must be positive")
        self.rate = rate
        self.per = per
        self._tokens = float(rate)
        self._updated = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        while True:
            async with self._lock:
                now = time.monotonic()
                self._tokens = min(
                    float(self.rate),
                    self._tokens + (now - self._updated) * self.rate / self.per,
                )
                self._updated = now
                if self._tokens >= 1:
                    self._tokens -= 1
                    return
                delay = (1 - self._tokens) * self.per / self.rate
            await asyncio.sleep(delay)

    def release(self) -> None:
        """Token buckets refill with time and need no explicit release."""
