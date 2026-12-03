"""Two-stage fetch and filter pipeline from Milestone 3."""

from __future__ import annotations

from pathlib import Path

from src.agents.news_filter_agent import NewsFilterAgent
from src.orchestrator import FetchOrchestrator


async def run_pipeline(
    orchestrator: FetchOrchestrator | None = None,
    filter_agent: NewsFilterAgent | None = None,
) -> dict[str, Path | int]:
    orchestrator = orchestrator or FetchOrchestrator()
    agent = filter_agent or NewsFilterAgent()
    articles = await orchestrator.fetch_all()
    source = Path("data/articles/all_articles.md")
    output = Path("data/context/filtered_articles.md")
    await agent.execute(str(source), str(output))
    return {"fetched": len(articles), "source": source, "filtered": output}


if __name__ == "__main__":
    import asyncio

    print(asyncio.run(run_pipeline()))
