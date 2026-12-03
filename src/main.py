"""CLI entry point for article fetching."""

from __future__ import annotations

import asyncio

from src.orchestrator import FetchOrchestrator


async def main() -> int:
    try:
        articles = await FetchOrchestrator().fetch_all()
        print(f"Fetched {len(articles)} articles into data/articles/all_articles.md")
        return 0
    except Exception as exc:  # pragma: no cover - command-line boundary
        print(f"Fetch pipeline failed: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
