"""News filter with LiteLLM function-calling support."""

from __future__ import annotations

import json
import re
from typing import Any

from src.agents.news_filter_agent import NewsFilterAgent
from src.tools.calculator import CALCULATOR_SCHEMA, calculator
from src.tools.web_search import WEB_SEARCH_SCHEMA, web_search


class EnhancedFilterAgent(NewsFilterAgent):
    def __init__(self, model: str | None = None, relevance_threshold: int = 6) -> None:
        super().__init__(
            model=model,
            tools=[CALCULATOR_SCHEMA, WEB_SEARCH_SCHEMA],
            relevance_threshold=relevance_threshold,
        )
        self.register_tool_function("calculator", calculator)
        self.register_tool_function("web_search", web_search)

    def _judge_relevance(self, article: dict[str, str]) -> dict[str, Any]:
        prompt = (
            "Judge this article's AI/ML relevance. Use tools only if needed. "
            "Return JSON with relevant, relevance_score, reasoning, key_topics.\n"
            f"Title: {article['title']}\nSummary: {article['summary']}"
        )
        try:
            response = self._call_llm_with_tools(prompt)
            match = re.search(r"```(?:json)?\s*(.*?)```", response, re.DOTALL)
            payload = json.loads((match.group(1) if match else response).strip())
            return {
                "relevant": bool(payload["relevant"]),
                "relevance_score": int(payload["relevance_score"]),
                "reasoning": str(payload["reasoning"]),
                "key_topics": payload.get("key_topics", []),
            }
        except Exception as exc:
            return {
                "relevant": False,
                "relevance_score": 0,
                "reasoning": f"Failed to judge: {exc}",
                "key_topics": [],
            }
