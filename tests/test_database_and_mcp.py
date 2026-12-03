import json
from datetime import datetime, timezone

import pytest

from src.database.db_manager import DatabaseManager
from src.mcp import database_server, hello_server


@pytest.mark.asyncio
async def test_database_crud_search_and_sources(tmp_path):
    db = DatabaseManager(tmp_path / "news.db")
    await db.initialize()
    payload = {
        "title": "AI release",
        "url": "https://example.com/ai",
        "source": "test",
        "published_at": datetime.now(timezone.utc).isoformat(),
        "summary": "A machine learning model",
    }
    assert await db.insert_article(payload)
    assert not await db.insert_article(payload)
    assert len(await db.query_articles("test")) == 1
    assert len(await db.search_articles("machine")) == 1
    assert await db.get_sources() == ["test"]
    with pytest.raises(ValueError):
        await db.insert_article({"title": "missing"})


@pytest.mark.asyncio
async def test_hello_tools():
    tools = await hello_server.list_tools()
    assert {tool.name for tool in tools} == {"greet", "add"}
    greeting = await hello_server.call_tool("greet", {"name": "Veeresh"})
    addition = await hello_server.call_tool("add", {"a": 2, "b": 5})
    assert "Veeresh" in greeting[0].text
    assert addition[0].text.endswith("7")
    with pytest.raises(ValueError):
        await hello_server.call_tool("missing", {})


@pytest.mark.asyncio
async def test_database_mcp_handlers(tmp_path):
    database_server.db_manager = DatabaseManager(tmp_path / "mcp.db")
    await database_server.db_manager.initialize()
    await database_server.db_manager.insert_article(
        {
            "title": "AI",
            "url": "https://ai",
            "source": "rss",
            "published_at": "2026-01-01",
            "summary": "ML",
        }
    )
    listed = await database_server.list_tools()
    assert len(listed) == 3
    queried = await database_server.call_tool("query_articles", {"limit": 2})
    searched = await database_server.call_tool("search_articles", {"query": "AI"})
    sources = await database_server.call_tool("get_sources", {})
    assert json.loads(queried[0].text)["total"] == 1
    assert json.loads(searched[0].text)["total"] == 1
    assert json.loads(sources[0].text)["sources"] == ["rss"]
