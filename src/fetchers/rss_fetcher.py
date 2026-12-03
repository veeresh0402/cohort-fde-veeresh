"""Asynchronous RSS fetcher."""

from __future__ import annotations

import asyncio

import aiohttp
import feedparser

from src.fetchers.base_fetcher import BaseFetcher
from src.models.article import Article
from src.utils.http import verified_connector


class RSSFetcher(BaseFetcher):
    def __init__(
        self,
        feed_url: str,
        transformer=None,
        storage=None,
        timeout: float = 15.0,
    ) -> None:
        super().__init__(transformer, storage)
        if not feed_url:
            raise ValueError("feed_url is required")
        self.feed_url = feed_url
        self.timeout = aiohttp.ClientTimeout(total=timeout)

    async def fetch(self) -> list[Article]:
        """Milestone-1-compatible alias."""
        return await self.fetch_articles()

    async def fetch_articles(self) -> list[Article]:
        try:
            async with aiohttp.ClientSession(
                timeout=self.timeout, connector=verified_connector()
            ) as session:
                async with session.get(self.feed_url) as response:
                    response.raise_for_status()
                    body = await response.read()
            feed = await asyncio.to_thread(feedparser.parse, body)
            return self.transformer.transform_rss(feed.entries)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            return []

    def get_source_name(self) -> str:
        return "rss"
