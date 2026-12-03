# Design Decisions

## Normalize at the boundary

All provider payloads become `Article` instances immediately, keeping parsing
details out of storage and agents.

## Dependency injection

Fetchers, storage, transformers, strategies, database managers, and agents can
be injected. The constructor ceremony makes extensions safe and tests fast.

## Graceful source failure

A source timeout returns an empty list so healthy sources continue. Invalid
caller arguments still raise clear exceptions.

## Markdown plus SQLite

Markdown is a debuggable handoff format; SQLite adds deduplication and search
without infrastructure.

## Provider-independent agents

LiteLLM selects the provider through `LITELLM_MODEL`. Tests replace that boundary
and never make billable calls.

## Safe tools

The calculator accepts a whitelisted arithmetic AST. Course web search remains
a deterministic mock; a real adapter can later implement the same schema.
