"""Shared secure HTTP configuration."""

from __future__ import annotations

import ssl

import aiohttp
import certifi


def verified_connector() -> aiohttp.TCPConnector:
    """Build a connector using certifi's portable CA trust store."""
    context = ssl.create_default_context(cafile=certifi.where())
    return aiohttp.TCPConnector(ssl=context)
