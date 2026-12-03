import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock, Mock

import pytest

from src.factories.fetcher_factory import FetcherFactory
from src.fetchers.base_fetcher import BaseFetcher
from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher
from src.models.article import Article
from src.orchestrator import FetchOrchestrator
from src.storage.markdown_storage import MarkdownStorage
from src.strategies.rate_limit_strategy import SemaphoreStrategy, TokenBucketStrategy
from src.transformers.article_transformer import ArticleTransformer
from src.utils.rate_limiter import RateLimiter


def test_factory(tmp_path):
    transformer = ArticleTransformer()
    storage = MarkdownStorage(tmp_path)
    assert isinstance(
        FetcherFactory.create("hackernews", transformer, storage), HackerNewsFetcher
    )
    assert isinstance(
        FetcherFactory.create(
            "rss", transformer, storage, feed_url="https://example.com/feed"
        ),
        RSSFetcher,
    )
    with pytest.raises(ValueError):
        FetcherFactory.create("rss", transformer, storage)
    with pytest.raises(ValueError):
        FetcherFactory.create("missing", transformer, storage)
    with pytest.raises(TypeError):
        FetcherFactory.register("bad", object)


@pytest.mark.asyncio
async def test_limiters():
    limiter = RateLimiter(2)
    active = 0
    maximum = 0

    async def work():
        nonlocal active, maximum
        async with limiter:
            active += 1
            maximum = max(maximum, active)
            await asyncio.sleep(0.01)
            active -= 1

    await asyncio.gather(*(work() for _ in range(5)))
    assert maximum == 2
    assert await limiter.execute(asyncio.sleep(0, result=3)) == 3
    with pytest.raises(ValueError):
        RateLimiter(0)

    semaphore = SemaphoreStrategy(1)
    await semaphore.acquire()
    semaphore.release()
    bucket = TokenBucketStrategy(2, 0.01)
    await bucket.acquire()
    bucket.release()


@pytest.mark.asyncio
async def test_orchestrator_dependency_injection(tmp_path):
    item = Article("Test", "https://test", datetime.now(timezone.utc), "mock")
    fetcher = Mock(spec=BaseFetcher)
    fetcher.fetch_and_save = AsyncMock(return_value=[item])
    storage = MarkdownStorage(tmp_path)
    orchestrator = FetchOrchestrator([fetcher], storage, ArticleTransformer())
    result = await orchestrator.fetch_all()
    assert result == [item]
    assert (tmp_path / "all_articles.md").exists()


@pytest.mark.asyncio
async def test_orchestrator_ignores_one_failed_source(tmp_path):
    failed = Mock(spec=BaseFetcher)
    failed.fetch_and_save = AsyncMock(side_effect=RuntimeError("offline"))
    ok = Mock(spec=BaseFetcher)
    ok.fetch_and_save = AsyncMock(return_value=[])
    result = await FetchOrchestrator(
        [failed, ok], MarkdownStorage(tmp_path), ArticleTransformer()
    ).fetch_all()
    assert result == []
