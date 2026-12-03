"""GitHub Trending scraper demonstrating the Open/Closed Principle."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import aiohttp
from bs4 import BeautifulSoup

from src.fetchers.base_fetcher import BaseFetcher
from src.models.article import Article
from src.strategies.rate_limit_strategy import RateLimitStrategy, TokenBucketStrategy
from src.utils.http import verified_connector


class GitHubTrendingFetcher(BaseFetcher):
    URL = "https://github.com/trending"

    def __init__(
        self,
        transformer=None,
        storage=None,
        rate_limiter: RateLimitStrategy | None = None,
        limit: int = 20,
        timeout: float = 15.0,
    ) -> None:
        super().__init__(transformer, storage)
        self.rate_limiter = rate_limiter or TokenBucketStrategy(10, 60)
        self.limit = limit
        self.timeout = aiohttp.ClientTimeout(total=timeout)

    async def fetch_articles(self) -> list[Article]:
        await self.rate_limiter.acquire()
        try:
            headers = {"User-Agent": "AIUpskillProject/1.0"}
            async with aiohttp.ClientSession(
                timeout=self.timeout,
                headers=headers,
                connector=verified_connector(),
            ) as session:
                async with session.get(self.URL) as response:
                    response.raise_for_status()
                    html = await response.text()
        except (aiohttp.ClientError, asyncio.TimeoutError):
            return []
        finally:
            self.rate_limiter.release()

        soup = BeautifulSoup(html, "html.parser")
        articles: list[Article] = []
        for repo in soup.select("article.Box-row")[: self.limit]:
            link = repo.select_one("h2 a")
            if link is None or not link.get("href"):
                continue
            title = "".join(link.get_text(" ", strip=True).split())
            description = repo.select_one("p")
            stars = repo.select_one("a[href$='/stargazers']")
            articles.append(
                Article(
                    title=title,
                    url=f"https://github.com{link['href']}",
                    published_at=datetime.now(timezone.utc),
                    source="github_trending",
                    summary=(
                        f"{description.get_text(' ', strip=True) if description else ''} "
                        f"(stars: {stars.get_text(' ', strip=True) if stars else 'n/a'})"
                    ).strip(),
                )
            )
        return articles

    def get_source_name(self) -> str:
        return "github_trending"
