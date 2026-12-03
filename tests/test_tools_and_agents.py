import json

import pytest

from src.agents.news_filter_agent import NewsFilterAgent
from src.agents.summarizer_agent import SummarizerAgent
from src.agents.writer_agent import WriterAgent
from src.tools.calculator import calculator
from src.tools.web_search import web_search


def test_tools_are_deterministic_and_safe():
    assert calculator("2 + 3 * 4")["result"] == 14
    assert not calculator("__import__('os').getcwd()")["success"]
    results = web_search("AI", 20)
    assert results["num_results"] == 10
    assert len(results["results"]) == 10


@pytest.mark.asyncio
async def test_filter_agent_parses_filters_and_saves(tmp_path, monkeypatch):
    source = tmp_path / "input.md"
    output = tmp_path / "output.md"
    source.write_text(
        "# Articles\n\n## AI model\n\n**URL:** https://ai\n\nA new LLM.\n\n---\n\n"
        "## Pizza\n\n**URL:** https://pizza\n\nA recipe.\n"
    )
    agent = NewsFilterAgent(model="test-model")

    def fake_call(prompt, system=None):
        if "Pizza" in prompt:
            return json.dumps(
                {
                    "relevant": False,
                    "relevance_score": 1,
                    "reasoning": "food",
                    "key_topics": [],
                }
            )
        return (
            "```json\n"
            + json.dumps(
                {
                    "relevant": True,
                    "relevance_score": 9,
                    "reasoning": "LLM",
                    "key_topics": ["LLM"],
                }
            )
            + "\n```"
        )

    monkeypatch.setattr(agent, "_call_llm", fake_call)
    execution = await agent.execute(str(source), str(output))
    assert execution["success"]
    assert "AI model" in output.read_text()
    assert "## Pizza" not in output.read_text()


def test_filter_agent_handles_invalid_llm_json(monkeypatch):
    agent = NewsFilterAgent(model="test-model")
    monkeypatch.setattr(agent, "_call_llm", lambda *_args, **_kwargs: "not json")
    assert (
        agent._judge_relevance({"title": "x", "summary": "y"})["relevance_score"] == 0
    )


@pytest.mark.asyncio
async def test_summarizer_and_writer(tmp_path, monkeypatch):
    filtered = tmp_path / "filtered.md"
    summary = tmp_path / "summary.md"
    newsletter = tmp_path / "newsletter.md"
    filtered.write_text(
        "## Model release\n\n**Relevance Score:** 9/10\n"
        "**Reasoning:** New model\n**Key Topics:** LLM, Release\n\n---\n"
    )
    summarizer = SummarizerAgent(model="test-model")
    monkeypatch.setattr(
        summarizer, "_call_llm", lambda *_args, **_kwargs: "Topic summary."
    )
    await summarizer.execute(str(filtered), str(summary))
    assert "Topic summary" in summary.read_text()

    writer = WriterAgent(model="test-model")
    monkeypatch.setattr(
        writer, "_call_llm", lambda *_args, **_kwargs: "Final newsletter."
    )
    await writer.execute(str(summary), str(newsletter))
    assert "Final newsletter" in newsletter.read_text()
