"""Asynchronous Hacker News fetcher."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from src.fetchers.base_fetcher import BaseFetcher
from src.models.article import Article
from src.strategies.rate_limit_strategy import RateLimitStrategy, SemaphoreStrategy
from src.utils.http import verified_connector


class HackerNewsFetcher(BaseFetcher):
    BASE_URL = "https://hacker-news.firebaseio.com/v0"

    def __init__(
        self,
        transformer=None,
        storage=None,
        rate_limiter: RateLimitStrategy | None = None,
        limit: int = 30,
        timeout: float = 15.0,
    ) -> None:
        super().__init__(transformer, storage)
        self.rate_limiter = rate_limiter or SemaphoreStrategy(10)
        self.limit = limit
        self.timeout = aiohttp.ClientTimeout(total=timeout)

    async def fetch(self, limit: int = 30) -> list[Article]:
        """Milestone-1-compatible API with a caller-selected limit."""
        return await self._fetch(limit)

    async def fetch_articles(self) -> list[Article]:
        return await self._fetch(self.limit)

    async def _fetch(self, limit: int) -> list[Article]:
        if limit < 0:
            raise ValueError("limit cannot be negative")
        try:
            async with aiohttp.ClientSession(
                timeout=self.timeout, connector=verified_connector()
            ) as session:
                ids = await self._fetch_top_story_ids(session)
                tasks = [self._fetch_story(item_id, session) for item_id in ids[:limit]]
                raw_results = await asyncio.gather(*tasks, return_exceptions=True)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            return []
        items = [item for item in raw_results if isinstance(item, dict)]
        return self.transformer.transform_hackernews(items)

    async def _fetch_top_story_ids(
        self, session: aiohttp.ClientSession | None = None
    ) -> list[int]:
        if session is None:
            async with aiohttp.ClientSession(
                timeout=self.timeout, connector=verified_connector()
            ) as owned:
                return await self._fetch_top_story_ids(owned)
        async with session.get(f"{self.BASE_URL}/topstories.json") as response:
            response.raise_for_status()
            payload = await response.json()
            if not isinstance(payload, list):
                raise ValueError("Hacker News returned an invalid story list")
            return [int(item_id) for item_id in payload]

    async def _fetch_story(
        self, story_id: int, session: aiohttp.ClientSession | None = None
    ) -> dict[str, Any] | None:
        if session is None:
            async with aiohttp.ClientSession(
                timeout=self.timeout, connector=verified_connector()
            ) as owned:
                return await self._fetch_story(story_id, owned)
        await self.rate_limiter.acquire()
        try:
            async with session.get(f"{self.BASE_URL}/item/{story_id}.json") as response:
                response.raise_for_status()
                payload = await response.json()
                return payload if isinstance(payload, dict) else None
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            return None
        finally:
            self.rate_limiter.release()

    def get_source_name(self) -> str:
        return "hackernews"
