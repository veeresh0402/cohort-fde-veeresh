"""LLM agent that filters articles for AI/ML relevance."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from src.agents.base_agent import BaseAgent


class NewsFilterAgent(BaseAgent):
    def __init__(
        self,
        model: str | None = None,
        tools: list[dict[str, Any]] | None = None,
        relevance_threshold: int = 6,
    ) -> None:
        super().__init__(model=model, tools=tools)
        if not 1 <= relevance_threshold <= 10:
            raise ValueError("relevance_threshold must be between 1 and 10")
        self.relevance_threshold = relevance_threshold

    async def _load_context(self, input_path: str) -> dict[str, Any]:
        content = Path(input_path).read_text(encoding="utf-8")
        return {"articles": self._parse_markdown(content)}

    @staticmethod
    def _parse_markdown(content: str) -> list[dict[str, str]]:
        articles: list[dict[str, str]] = []
        for section in content.split("---"):
            title_match = re.search(r"^##\s+(.+)$", section, flags=re.MULTILINE)
            if not title_match:
                continue
            url_match = re.search(
                r"\*\*URL:\*\*\s*(.+?)(?:\s{2})?$", section, re.MULTILINE
            )
            metadata = {
                line for line in section.splitlines() if line.lstrip().startswith("**")
            }
            paragraphs = [
                line.strip()
                for line in section.splitlines()
                if line.strip() and not line.startswith("#") and line not in metadata
            ]
            articles.append(
                {
                    "title": title_match.group(1).strip(),
                    "url": url_match.group(1).strip() if url_match else "",
                    "summary": paragraphs[-1] if paragraphs else "",
                }
            )
        return articles

    async def _process(self, context: dict[str, Any]) -> dict[str, Any]:
        filtered: list[dict[str, Any]] = []
        articles = context.get("articles", [])
        for article in articles:
            judgment = self._judge_relevance(article)
            if (
                judgment["relevant"]
                and judgment["relevance_score"] >= self.relevance_threshold
            ):
                filtered.append({**article, **judgment})
        return {
            "filtered_articles": filtered,
            "total_input": len(articles),
            "total_output": len(filtered),
        }

    def _judge_relevance(self, article: dict[str, str]) -> dict[str, Any]:
        prompt = f"""Judge whether this news article is relevant to AI or machine learning.

Title: {article['title']}
Summary: {article['summary']}

Relevant areas include ML, LLMs, neural networks, computer vision, NLP,
AI research, applications, safety, ethics, and deep learning.
Return ONLY JSON with keys: relevant (boolean), relevance_score (1-10),
reasoning (string), and key_topics (array of strings)."""
        try:
            response = self._call_llm(prompt)
            match = re.search(r"```(?:json)?\s*(.*?)```", response, re.DOTALL)
            payload = json.loads((match.group(1) if match else response).strip())
            relevant = payload["relevant"]
            score = int(payload["relevance_score"])
            reasoning = str(payload["reasoning"])
            if not isinstance(relevant, bool) or not 0 <= score <= 10:
                raise ValueError("invalid relevance response")
            topics = payload.get("key_topics", [])
            return {
                "relevant": relevant,
                "relevance_score": score,
                "reasoning": reasoning,
                "key_topics": topics if isinstance(topics, list) else [],
            }
        except (
            KeyError,
            TypeError,
            ValueError,
            json.JSONDecodeError,
            RuntimeError,
        ) as exc:
            return {
                "relevant": False,
                "relevance_score": 0,
                "reasoning": f"Failed to judge: {exc}",
                "key_topics": [],
            }

    async def _save_result(self, result: dict[str, Any], output_path: str) -> None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        total = result["total_input"]
        rate = result["total_output"] / total * 100 if total else 0
        lines = [
            "# Filtered AI/ML Articles",
            "",
            f"**Total Input:** {total}",
            f"**Total Output:** {result['total_output']}",
            f"**Filter Rate:** {rate:.1f}%",
            "",
            "---",
            "",
        ]
        for article in result["filtered_articles"]:
            lines.extend(
                [
                    f"## {article['title']}",
                    "",
                    f"**URL:** {article['url']}",
                    f"**Relevance Score:** {article['relevance_score']}/10",
                    f"**Reasoning:** {article['reasoning']}",
                    f"**Key Topics:** {', '.join(article['key_topics'])}",
                    "",
                    article["summary"],
                    "",
                    "---",
                    "",
                ]
            )
        path.write_text("\n".join(lines), encoding="utf-8")
