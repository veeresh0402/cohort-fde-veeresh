"""MCP facade over the article database."""

from __future__ import annotations

import asyncio
import json
import os

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from src.database.db_manager import DatabaseManager

server = Server("database-server")
db_manager: DatabaseManager | None = None


async def init_db() -> DatabaseManager:
    global db_manager
    if db_manager is None:
        db_manager = DatabaseManager(os.getenv("NEWS_DB_PATH", "data/news_agent.db"))
        await db_manager.initialize()
    return db_manager


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="query_articles",
            description="Query articles, optionally filtering by source",
            inputSchema={
                "type": "object",
                "properties": {
                    "source": {"type": "string"},
                    "limit": {"type": "integer", "default": 50},
                },
            },
        ),
        Tool(
            name="search_articles",
            description="Search article titles and summaries",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "limit": {"type": "integer", "default": 20},
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="get_sources",
            description="List distinct article sources",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    db = await init_db()
    if name == "query_articles":
        articles = await db.query_articles(
            arguments.get("source"), arguments.get("limit", 50)
        )
        payload = {"total": len(articles), "articles": articles}
    elif name == "search_articles":
        articles = await db.search_articles(
            arguments["query"], arguments.get("limit", 20)
        )
        payload = {
            "total": len(articles),
            "query": arguments["query"],
            "articles": articles,
        }
    elif name == "get_sources":
        sources = await db.get_sources()
        payload = {"total": len(sources), "sources": sources}
    else:
        raise ValueError(f"Unknown tool: {name}")
    return [TextContent(type="text", text=json.dumps(payload, indent=2))]


async def main() -> None:
    await init_db()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
