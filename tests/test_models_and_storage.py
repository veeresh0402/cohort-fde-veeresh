from datetime import datetime, timezone

import pytest

from src.models.article import Article
from src.storage.markdown_storage import MarkdownStorage
from src.transformers.article_transformer import ArticleTransformer


def article(**overrides):
    values = {
        "title": "An article",
        "url": "https://example.com/a",
        "published_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
        "source": "test",
        "summary": "Summary",
        "score": 4,
    }
    values.update(overrides)
    return Article(**values)


def test_article_validation_markdown_and_dict():
    item = article()
    assert "## An article" in item.to_markdown()
    assert item.to_dict()["published_at"].startswith("2026-01-01")
    with pytest.raises(ValueError):
        article(title="")
    with pytest.raises(ValueError):
        article(url="")
    with pytest.raises(TypeError):
        article(published_at="yesterday")


def test_transformer_handles_hn_and_rss():
    transformer = ArticleTransformer()
    hn = transformer.transform_hackernews(
        [
            {
                "title": "AI",
                "url": "https://a",
                "time": 0,
                "text": "<b>Hi</b>",
                "score": 3,
            },
            {"title": "Ask HN"},
        ]
    )
    rss = transformer.transform_rss(
        [
            {
                "title": "RSS",
                "link": "https://r",
                "published": "bad",
                "summary": "<p>Body</p>",
            }
        ]
    )
    assert len(hn) == 1 and hn[0].summary == "Hi"
    assert len(rss) == 1 and rss[0].summary == "Body"


def test_markdown_storage(tmp_path):
    storage = MarkdownStorage(tmp_path)
    path = storage.save([article()], "items.md")
    content = path.read_text()
    assert "Total Articles:** 1" in content
    assert "An article" in content
    assert storage.save([]).exists()
