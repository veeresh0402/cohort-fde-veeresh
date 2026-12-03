"""Smoke-test client for the hello-world MCP server."""

from __future__ import annotations

import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_hello_server() -> tuple[str, str]:
    parameters = StdioServerParameters(
        command=sys.executable, args=["-m", "src.mcp.hello_server"]
    )
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            greeting = await session.call_tool("greet", {"name": "Alice"})
            addition = await session.call_tool("add", {"a": 5, "b": 3})
            return greeting.content[0].text, addition.content[0].text


if __name__ == "__main__":
    print(asyncio.run(test_hello_server()))
