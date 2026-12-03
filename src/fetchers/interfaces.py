"""Small optional fetcher capabilities (ISP)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.models.article import Article


class AuthenticatedFetcher(ABC):
    @abstractmethod
    async def authenticate(self) -> bool:
        """Authenticate with a protected source."""


class PaginatedFetcher(ABC):
    @abstractmethod
    async def fetch_page(self, page: int) -> list[Article]:
        """Fetch a one-indexed page."""
