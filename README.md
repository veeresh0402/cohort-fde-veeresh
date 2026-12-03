# AI Upskill Project

A local, provider-agnostic multi-agent pipeline that fetches technology news,
filters it for AI/ML relevance, summarizes the results, and writes a newsletter.

## Features

- Concurrent Hacker News, RSS, and GitHub Trending fetchers
- SOLID interfaces plus Factory, Strategy, and Template Method patterns
- LiteLLM agents with optional function calling
- SQLite storage exposed through Model Context Protocol (MCP) tools
- Filter → Summarize → Write multi-agent pipeline
- Golden-dataset evaluation with accuracy, precision, recall, and F1
- Offline unit tests that do not consume API credits

## Setup

Requires Python 3.11+ and one LiteLLM-supported provider key.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

For OpenAI, configure the gitignored `.env` file:

```dotenv
LITELLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=your-key-here
```

Never commit `.env`.

## Run

```bash
python -m src.main                 # fetch only
python -m src.pipeline             # fetch and filter
python -m src.complete_pipeline    # full multi-agent flow
python -m src.evaluation.evaluator # golden-dataset evaluation
```

Outputs are written under `data/articles`, `data/context`, `data/output`, and
`data/evaluation`. The local SQLite database is `data/news_agent.db`.

## Architecture

```text
Hacker News ─┐
RSS ─────────┼─> FetchOrchestrator ─> Markdown + SQLite/MCP
GitHub ──────┘                               │
                                            v
                               Filter -> Summarize -> Write
                                            │
                                            v
                                  data/output/newsletter.md
```

See [docs/architecture.md](docs/architecture.md) for design details and
[docs/deployment.md](docs/deployment.md) for local operation guidance.

## Tests and quality

```bash
pytest -q
pytest --cov=src --cov-report=term-missing
ruff check src tests
ruff format --check src tests
```

Network and LLM boundaries are faked during tests.

## Project layout

`src/` contains agents, fetchers, database and MCP adapters, models, storage,
strategies, tools, transformations, and evaluation. Course specifications remain
available in `docs/milestones/`.

## Completed milestones

- Milestone 1: async news fetcher
- Milestone 2: SOLID refactoring and design patterns
- Milestone 3: first agent and function calling
- Milestone 4: MCP-powered multi-agent pipeline
- Milestone 5: evaluation and documentation
