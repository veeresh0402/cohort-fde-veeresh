"""End-to-end fetch, persist, filter, summarize, and write pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.agents.news_filter_agent import NewsFilterAgent
from src.agents.summarizer_agent import SummarizerAgent
from src.agents.writer_agent import WriterAgent
from src.database.db_manager import DatabaseManager
from src.orchestrator import FetchOrchestrator


async def run_complete_pipeline(
    orchestrator: FetchOrchestrator | None = None,
    database: DatabaseManager | None = None,
    filter_agent: NewsFilterAgent | None = None,
    summarizer: SummarizerAgent | None = None,
    writer: WriterAgent | None = None,
) -> dict[str, Any]:
    orchestrator = orchestrator or FetchOrchestrator()
    database = database or DatabaseManager()
    filter_agent = filter_agent or NewsFilterAgent()
    summarizer = summarizer or SummarizerAgent()
    writer = writer or WriterAgent()

    articles = await orchestrator.fetch_all()
    await database.initialize()
    for article in articles:
        await database.insert_article(article.to_dict())

    fetch_path = Path("data/articles/all_articles.md")
    filter_path = Path("data/context/filtered_articles.md")
    summary_path = Path("data/context/summary.md")
    newsletter_path = Path("data/output/newsletter.md")
    await filter_agent.execute(str(fetch_path), str(filter_path))
    await summarizer.execute(str(filter_path), str(summary_path))
    await writer.execute(str(summary_path), str(newsletter_path))

    return {
        "fetched": len(articles),
        "database_articles": len(await database.query_articles(limit=1000)),
        "filtered": filter_path,
        "summary": summary_path,
        "newsletter": newsletter_path,
    }


if __name__ == "__main__":
    import asyncio

    print(asyncio.run(run_complete_pipeline()))
