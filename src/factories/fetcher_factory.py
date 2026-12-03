"""Configurable factory for news fetchers."""

from __future__ import annotations

from typing import Type

from src.fetchers.base_fetcher import BaseFetcher
from src.fetchers.github_trending_fetcher import GitHubTrendingFetcher
from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher


class FetcherFactory:
    _fetchers: dict[str, Type[BaseFetcher]] = {
        "hackernews": HackerNewsFetcher,
        "rss": RSSFetcher,
        "github": GitHubTrendingFetcher,
        "github_trending": GitHubTrendingFetcher,
    }

    @classmethod
    def create(cls, source_type: str, transformer, storage, **kwargs) -> BaseFetcher:
        try:
            fetcher_class = cls._fetchers[source_type]
        except KeyError as exc:
            raise ValueError(f"Unknown fetcher type: {source_type}") from exc
        if fetcher_class is RSSFetcher and not kwargs.get("feed_url"):
            raise ValueError("RSS fetcher requires feed_url")
        if fetcher_class is RSSFetcher:
            feed_url = kwargs.pop("feed_url")
            return fetcher_class(feed_url, transformer, storage, **kwargs)
        return fetcher_class(transformer, storage, **kwargs)

    @classmethod
    def register(cls, name: str, fetcher_class: Type[BaseFetcher]) -> None:
        if not issubclass(fetcher_class, BaseFetcher):
            raise TypeError("fetcher_class must inherit BaseFetcher")
        cls._fetchers[name] = fetcher_class

    @classmethod
    def get_available_types(cls) -> list[str]:
        return sorted(cls._fetchers)
