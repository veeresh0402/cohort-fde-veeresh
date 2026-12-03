"""Markdown article storage."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Sequence

from src.models.article import Article
from src.storage.base_storage import ArticleStorage


class MarkdownStorage(ArticleStorage):
    """Store normalized articles in a human-readable format."""

    def __init__(self, base_path: str | Path = "data/articles") -> None:
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(self, articles: Sequence[Article], filename: str | None = None) -> Path:
        filename = filename or f"articles_{datetime.now():%Y-%m-%d_%H-%M}.md"
        filepath = self.base_path / filename
        header = (
            "# News Articles\n\n"
            f"**Generated:** {datetime.now():%Y-%m-%d %H:%M:%S}\n\n"
            f"**Total Articles:** {len(articles)}\n\n---\n\n"
        )
        body = "\n---\n\n".join(article.to_markdown().rstrip() for article in articles)
        filepath.write_text(header + body + ("\n" if body else ""), encoding="utf-8")
        return filepath
