#!/usr/bin/env python3
"""Import generated markdown article snapshots into SQLite."""

from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.database.db_manager import DatabaseManager


def parse_articles(content: str) -> list[dict]:
    articles: list[dict] = []
    for section in content.split("---"):
        fields = {
            name.lower(): match.group(1).strip()
            for name in ("Source", "URL", "Published", "Score")
            if (
                match := re.search(
                    rf"\*\*{name}:\*\*\s*(.+?)(?:\s{{2}})?$", section, re.MULTILINE
                )
            )
        }
        title = re.search(r"^##\s+(.+)$", section, re.MULTILINE)
        if not title or not fields.get("url"):
            continue
        non_metadata = [
            line.strip()
            for line in section.splitlines()
            if line.strip() and not line.startswith("#") and not line.startswith("**")
        ]
        articles.append(
            {
                "title": title.group(1).strip(),
                "url": fields["url"],
                "source": fields.get("source", "unknown"),
                "published_at": fields.get("published", "1970-01-01"),
                "score": int(fields.get("score", 0)),
                "summary": non_metadata[-1] if non_metadata else "",
            }
        )
    return articles


async def populate(
    source: str | Path = "data/articles/all_articles.md",
    database_path: str | Path = "data/news_agent.db",
) -> int:
    articles = parse_articles(Path(source).read_text(encoding="utf-8"))
    database = DatabaseManager(database_path)
    await database.initialize()
    for article in articles:
        await database.insert_article(article)
    return len(await database.query_articles(limit=1000))


if __name__ == "__main__":
    print(f"Database contains {asyncio.run(populate())} articles")
