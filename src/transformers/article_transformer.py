"""Transform provider-specific payloads into :class:`Article` objects."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

from dateutil import parser as date_parser

from src.models.article import Article


class ArticleTransformer:
    """Own all source-to-domain transformation logic (SRP)."""

    def transform_hackernews(
        self, raw_data: Iterable[Mapping[str, Any]]
    ) -> list[Article]:
        articles: list[Article] = []
        for item in raw_data:
            if not item or not item.get("url") or not item.get("title"):
                continue
            timestamp = item.get("time", 0)
            try:
                published = datetime.fromtimestamp(float(timestamp), tz=timezone.utc)
            except (TypeError, ValueError, OSError):
                published = datetime.now(timezone.utc)
            articles.append(
                Article(
                    title=str(item["title"]),
                    url=str(item["url"]),
                    published_at=published,
                    source="hackernews",
                    summary=self._strip_html(str(item.get("text", "")))[:200],
                    score=int(item.get("score", 0) or 0),
                )
            )
        return articles

    def transform_rss(self, entries: Iterable[Mapping[str, Any]]) -> list[Article]:
        articles: list[Article] = []
        for entry in entries:
            title = str(entry.get("title", "")).strip()
            url = str(entry.get("link", "")).strip()
            if not title or not url:
                continue
            articles.append(
                Article(
                    title=title,
                    url=url,
                    published_at=self._parse_date(
                        entry.get("published") or entry.get("updated")
                    ),
                    source="rss",
                    summary=self._strip_html(
                        str(entry.get("summary") or entry.get("description") or "")
                    )[:200],
                )
            )
        return articles

    @staticmethod
    def _strip_html(value: str) -> str:
        return re.sub(r"<[^>]+>", "", value).strip()

    @staticmethod
    def _parse_date(value: Any) -> datetime:
        if not value:
            return datetime.now(timezone.utc)
        try:
            parsed = date_parser.parse(str(value))
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        except (TypeError, ValueError, OverflowError):
            return datetime.now(timezone.utc)
