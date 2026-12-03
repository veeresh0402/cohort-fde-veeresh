# Architecture

## Overview

The system is a local async news pipeline. External source adapters normalize
records into one `Article` model, the orchestrator persists a readable snapshot,
and three agents progressively filter, summarize, and publish the content.

## Design principles

- **Single responsibility:** fetching, transformation, storage, agent behavior,
  database access, and orchestration are separate.
- **Open/closed:** new sources subclass `BaseFetcher` and register with the
  factory without changing existing adapters.
- **Liskov substitution:** every fetcher returns `list[Article]`, including an
  empty list on recoverable source failure.
- **Interface segregation:** authentication and pagination are optional,
  separate interfaces.
- **Dependency inversion:** orchestration depends on injected abstractions.

Factory constructs adapters, Strategy swaps rate limits, and base fetcher and
agent classes use Template Method workflows.

## Data flow

1. `FetchOrchestrator` concurrently invokes configured source adapters.
2. `ArticleTransformer` normalizes provider payloads.
3. Markdown snapshots and deduplicated SQLite records are persisted.
4. The database MCP server exposes query, search, and source-list tools.
5. `NewsFilterAgent` scores relevance.
6. `SummarizerAgent` groups relevant items by topic.
7. `WriterAgent` produces the newsletter.
8. `FilterEvaluator` compares decisions with a labeled golden dataset.

## Reliability and security

- Requests have timeouts, rate controls, and graceful failure semantics.
- SQL uses parameters; article URLs are unique.
- LLM output is schema-checked before downstream use.
- The calculator parses a restricted AST instead of using `eval`.
- Secrets load from gitignored `.env` and are never logged.
- Offline tests mock HTTP and LLM boundaries.

## Technology choices

Python provides async I/O and mature testing. LiteLLM keeps agents
provider-independent. SQLite needs no server. MCP exposes reusable tools through
a standard boundary. Markdown makes intermediate state readable and diffable.

## Extension points

- Register another `BaseFetcher` implementation.
- Add an `ArticleStorage` adapter.
- Add MCP tools while preserving the `SearchSkill` abstraction.
- Grow the golden dataset and run evaluations in CI.
