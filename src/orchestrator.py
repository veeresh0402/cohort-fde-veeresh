"""Concurrent orchestration for independent news sources."""

from __future__ import annotations

import asyncio
from collections.abc import Sequence

from src.fetchers.base_fetcher import BaseFetcher
from src.fetchers.github_trending_fetcher import GitHubTrendingFetcher
from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher
from src.models.article import Article
from src.storage.base_storage import ArticleStorage
from src.storage.markdown_storage import MarkdownStorage
from src.transformers.article_transformer import ArticleTransformer


class FetchOrchestrator:
    def __init__(
        self,
        fetchers: Sequence[BaseFetcher] | None = None,
        storage: ArticleStorage | None = None,
        transformer: ArticleTransformer | None = None,
    ) -> None:
        self.transformer = transformer or ArticleTransformer()
        self.storage = storage or MarkdownStorage()
        self.fetchers = (
            list(fetchers)
            if fetchers is not None
            else [
                HackerNewsFetcher(self.transformer, self.storage),
                RSSFetcher(
                    "https://hnrss.org/frontpage", self.transformer, self.storage
                ),
                GitHubTrendingFetcher(self.transformer, self.storage),
            ]
        )

    async def fetch_all(self) -> list[Article]:
        results = await asyncio.gather(
            *(fetcher.fetch_and_save() for fetcher in self.fetchers),
            return_exceptions=True,
        )
        articles: list[Article] = []
        for result in results:
            if not isinstance(result, BaseException):
                articles.extend(result)
        if articles:
            self.storage.save(articles, "all_articles.md")
        return articles
