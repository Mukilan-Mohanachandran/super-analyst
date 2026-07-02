# Changelog

All notable changes to **super-analyst** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

- **Langfuse observability** — OpenTelemetry + OpenInference tracing for turns, graph nodes, MCP tools, and LLM calls; deterministic scores for retries, errors, and routing; docs for UI LLM-as-judge evaluators
- **`off_scope` intent** — politely refuses creative and general-knowledge requests (poems, jokes, weather, etc.) while keeping greetings and agent-capability questions on the fast path
- Regex heuristics override misclassified off-scope queries even when the planner labels them `conversational`

### Documentation

- Production documentation suite under `docs/` (10 topic guides including observability)
- Documentation hub with recommended reading order
- Trimmed release notes; README slimmed to landing page
- `scripts/verify_setup.py` for local setup checks
- MIT LICENSE

### Planned (Phase 2 candidates)

- Vector store / document chunk retrieval (true RAG layer)
- Multi-data-source routing
- FastAPI web UI / streaming chat API
- Persistent chat history across sessions

---

## [0.1.0] — 2026-07-02

Initial release.

### Added

#### Core agent (Phase 1)

- LangGraph `StateGraph` workflow: planner → schema discovery → SQL generation → MCP execution → response formatting
- MCP client with **stdio** and **streamable-http** transport support
- Typed wrappers for all 8 psql-mcp tools with client-side `asyncio.timeout`
- Self-correction retry loop (up to `MAX_SQL_RETRIES`) on SQL errors and query timeouts
- PostGIS-aware SQL generation prompts
- Dual LLM provider support: OpenAI and Anthropic (env-driven)
- Five-layer query timeout protection (MCP server, client, retry, prompt, graph)
- `super-analyst` CLI entrypoint for one-shot queries
- Exception unwrapping for nested `ExceptionGroup` errors (clear CLI messages)

#### Interactive chat

- `super-analyst chat` REPL with in-session conversation memory
- Long-lived MCP connection across chat turns
- Schema context cache (skip rediscovery on follow-ups)
- Rich live step panel showing graph node progress
- REPL commands: `/exit`, `/clear`, `/history`, `/steps`
- `-v` / `--verbose` flag for one-shot step visibility
- `CHAT_HISTORY_MAX_TURNS` and `CHAT_VERBOSE` configuration

#### Intent routing

- Planner classifies intent: `analytics`, `conversational`, `meta`
- `chat_response` node — fast path bypassing SQL/MCP for non-analytics messages
- Intent heuristics safety net for schema/table listing and data follow-ups
- `information_schema` guidance in SQL generator for introspection queries

#### Testing and docs

- 42 unit tests (routing, memory, intent, display, MCP helpers, planner parsing)
- `README.md`, `.env.example`, `.gitignore`
- Release notes and changelog

### Dependencies

- langgraph, langchain-core, langchain-openai, langchain-anthropic
- mcp, pydantic-settings, python-dotenv, httpx, rich
