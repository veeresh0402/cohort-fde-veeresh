"""Deterministic mock search tool used by the course's function-calling lesson."""

from __future__ import annotations

from typing import Any


def web_search(query: str, num_results: int = 3) -> dict[str, Any]:
    count = max(1, min(int(num_results), 10))
    results = [
        {
            "title": f"Mock result {index + 1} for: {query}",
            "url": f"https://example.com/search/{index + 1}",
            "snippet": f"Deterministic course result for '{query}'.",
        }
        for index in range(count)
    ]
    return {"success": True, "query": query, "num_results": count, "results": results}


WEB_SEARCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "Return mock search context for a query.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "num_results": {
                    "type": "integer",
                    "default": 3,
                    "minimum": 1,
                    "maximum": 10,
                },
            },
            "required": ["query"],
        },
    },
}
