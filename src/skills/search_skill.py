"""Reusable article-search skill backed by an MCP server."""

from __future__ import annotations

import json
import sys
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class SearchSkill:
    def __init__(self, server_params: StdioServerParameters | None = None) -> None:
        self.server_params = server_params or StdioServerParameters(
            command=sys.executable, args=["-m", "src.mcp.database_server"]
        )

    async def search(self, query: str, limit: int = 10) -> dict[str, Any]:
        try:
            async with stdio_client(self.server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool(
                        "search_articles", {"query": query, "limit": limit}
                    )
            data = json.loads(result.content[0].text)
            return {"success": True, "query": query, **data}
        except Exception as exc:
            return {
                "success": False,
                "query": query,
                "total": 0,
                "error": str(exc),
                "articles": [],
            }
