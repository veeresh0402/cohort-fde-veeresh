"""Fetcher contracts and template workflow."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.models.article import Article
from src.storage.base_storage import ArticleStorage
from src.storage.markdown_storage import MarkdownStorage
from src.transformers.article_transformer import ArticleTransformer


class BaseFetcher(ABC):
    def __init__(
        self,
        transformer: ArticleTransformer | None = None,
        storage: ArticleStorage | None = None,
    ) -> None:
        self.transformer = transformer or ArticleTransformer()
        self.storage = storage or MarkdownStorage()

    @abstractmethod
    async def fetch_articles(self) -> list[Article]:
        """Fetch and normalize source articles; return [] on source failure."""

    @abstractmethod
    def get_source_name(self) -> str:
        """Return the source identifier."""

    async def fetch_and_save(self) -> list[Article]:
        """Template method shared by every fetcher."""
        articles = await self.fetch_articles()
        if articles:
            self.storage.save(articles, f"{self.get_source_name()}_articles.md")
        return articles
