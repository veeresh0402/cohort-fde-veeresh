"""Storage abstractions."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Sequence

from src.models.article import Article


class ArticleStorage(ABC):
    """Port implemented by article persistence adapters (DIP)."""

    @abstractmethod
    def save(self, articles: Sequence[Article], filename: str | None = None) -> Path:
        """Persist articles and return their location."""
