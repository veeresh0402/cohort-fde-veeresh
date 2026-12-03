"""Topic summarization agent."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.agents.base_agent import BaseAgent
from src.skills.search_skill import SearchSkill


class SummarizerAgent(BaseAgent):
    def __init__(
        self, model: str | None = None, search_skill: SearchSkill | None = None
    ) -> None:
        super().__init__(model=model)
        self.search_skill = search_skill or SearchSkill()

    async def _load_context(self, input_path: str) -> dict[str, Any]:
        content = Path(input_path).read_text(encoding="utf-8")
        return {"articles": self._parse_markdown(content)}

    @staticmethod
    def _parse_markdown(content: str) -> list[dict[str, Any]]:
        articles: list[dict[str, Any]] = []
        for section in content.split("---"):
            title = re.search(r"^##\s+(.+)$", section, re.MULTILINE)
            if not title:
                continue
            score = re.search(r"\*\*Relevance Score:\*\*\s*(\d+)", section)
            reasoning = re.search(r"\*\*Reasoning:\*\*\s*(.+)", section)
            topics = re.search(r"\*\*Key Topics:\*\*\s*(.*)", section)
            articles.append(
                {
                    "title": title.group(1).strip(),
                    "relevance": int(score.group(1)) if score else 0,
                    "reasoning": reasoning.group(1).strip() if reasoning else "",
                    "topics": topics.group(1).strip() if topics else "Other",
                }
            )
        return articles

    async def _process(self, context: dict[str, Any]) -> dict[str, Any]:
        grouped: dict[str, list[dict[str, Any]]] = {}
        for article in context.get("articles", []):
            topic = (article["topics"].split(",")[0] or "Other").strip()
            grouped.setdefault(topic, []).append(article)
        summaries = {
            topic: self._summarize_topic(topic, articles)
            for topic, articles in grouped.items()
        }
        return {
            "topics": grouped,
            "summaries": summaries,
            "total_articles": len(context.get("articles", [])),
        }

    def _summarize_topic(self, topic: str, articles: list[dict[str, Any]]) -> str:
        article_text = "\n".join(
            f"- {article['title']}: {article['reasoning']}" for article in articles
        )
        return self._call_llm(
            f"Summarize these {topic} articles in 2-3 concise sentences:\n{article_text}"
        ).strip()

    async def _save_result(self, result: dict[str, Any], output_path: str) -> None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# AI/ML Daily Digest - Summary",
            "",
            f"**Total Articles:** {result['total_articles']}",
            "",
        ]
        for topic, summary in result["summaries"].items():
            lines.extend(
                [
                    f"## {topic} ({len(result['topics'][topic])} articles)",
                    "",
                    summary,
                    "",
                    "---",
                    "",
                ]
            )
        path.write_text("\n".join(lines), encoding="utf-8")
