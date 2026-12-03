"""Semaphore-based concurrency limiter."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable
from typing import TypeVar

T = TypeVar("T")


class RateLimiter:
    def __init__(self, max_concurrent: int = 10) -> None:
        if max_concurrent < 1:
            raise ValueError("max_concurrent must be positive")
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def __aenter__(self) -> "RateLimiter":
        await self.semaphore.acquire()
        return self

    async def __aexit__(
        self, exc_type: object, exc_val: object, exc_tb: object
    ) -> None:
        self.semaphore.release()

    async def execute(self, operation: Awaitable[T]) -> T:
        async with self:
            return await operation
