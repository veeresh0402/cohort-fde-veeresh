"""Core article model shared by fetchers, storage, and agents."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class Article:
    """A normalized news article."""

    title: str
    url: str
    published_at: datetime
    source: str
    summary: str = ""
    score: int = 0

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        self.url = self.url.strip()
        self.source = self.source.strip()
        if not self.title:
            raise ValueError("Article must have a title")
        if not self.url:
            raise ValueError("Article must have a URL")
        if not isinstance(self.published_at, datetime):
            raise TypeError("published_at must be a datetime")

    def to_markdown(self) -> str:
        """Render the stable markdown format consumed by later milestones."""
        return (
            f"## {self.title}\n\n"
            f"**Source:** {self.source}  \n"
            f"**URL:** {self.url}  \n"
            f"**Published:** {self.published_at.strftime('%Y-%m-%d %H:%M')}  \n"
            f"**Score:** {self.score}\n\n"
            f"{self.summary.strip()}\n"
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a database-friendly representation."""
        result = asdict(self)
        result["published_at"] = self.published_at.isoformat()
        return result
