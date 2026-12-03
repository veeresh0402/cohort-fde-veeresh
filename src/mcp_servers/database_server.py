"""Compatibility export for the original starter-directory layout."""

from src.mcp.database_server import call_tool, init_db, list_tools, main, server

__all__ = ["call_tool", "init_db", "list_tools", "main", "server"]
