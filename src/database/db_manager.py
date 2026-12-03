"""Async SQLite persistence for normalized articles."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Mapping

import aiosqlite


class DatabaseManager:
    def __init__(self, db_path: str | Path = "data/news_agent.db") -> None:
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

    async def initialize(self) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.executescript(
                """
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT UNIQUE NOT NULL,
                    source TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    summary TEXT DEFAULT '',
                    score INTEGER DEFAULT 0,
                    relevance_score INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_source ON articles(source);
                CREATE INDEX IF NOT EXISTS idx_published ON articles(published_at);
                """
            )
            await db.commit()

    async def insert_article(self, article: Mapping[str, Any]) -> bool:
        required = ("title", "url", "source", "published_at")
        missing = [key for key in required if not article.get(key)]
        if missing:
            raise ValueError(f"Missing article fields: {', '.join(missing)}")
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT OR IGNORE INTO articles
                (title, url, source, published_at, summary, score, relevance_score)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    article["title"],
                    article["url"],
                    article["source"],
                    str(article["published_at"]),
                    article.get("summary", ""),
                    int(article.get("score", 0) or 0),
                    int(article.get("relevance_score", 0) or 0),
                ),
            )
            await db.commit()
            return cursor.rowcount > 0

    async def query_articles(
        self, source: str | None = None, limit: int = 50
    ) -> list[dict]:
        limit = max(0, min(int(limit), 1000))
        query = "SELECT * FROM articles"
        params: list[Any] = []
        if source:
            query += " WHERE source = ?"
            params.append(source)
        query += " ORDER BY published_at DESC LIMIT ?"
        params.append(limit)
        return await self._fetch_all(query, params)

    async def search_articles(self, query: str, limit: int = 20) -> list[dict]:
        pattern = f"%{query}%"
        return await self._fetch_all(
            """
            SELECT * FROM articles
            WHERE title LIKE ? COLLATE NOCASE OR summary LIKE ? COLLATE NOCASE
            ORDER BY published_at DESC LIMIT ?
            """,
            [pattern, pattern, max(0, min(int(limit), 1000))],
        )

    async def get_sources(self) -> list[str]:
        rows = await self._fetch_all(
            "SELECT DISTINCT source FROM articles ORDER BY source", []
        )
        return [str(row["source"]) for row in rows]

    async def _fetch_all(self, query: str, params: list[Any]) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = sqlite3.Row
            async with db.execute(query, params) as cursor:
                return [dict(row) for row in await cursor.fetchall()]
