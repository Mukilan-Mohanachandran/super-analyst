# Observability

Production tracing and metrics for **super-analyst** using [Langfuse](https://langfuse.com), [OpenTelemetry](https://opentelemetry.io/), and [OpenInference](https://github.com/Arize-ai/openinference) conventions.

Observability is **disabled by default**. Enable it when you have a Langfuse project (cloud or self-hosted).

> **Important:** Set `LANGFUSE_ENABLED=true`. Public/secret keys and `LANGFUSE_BASE_URL` alone are not enough — without the master switch, no traces are sent.

---

## Quick start

1. Create a Langfuse project and copy the public/secret keys.
2. Add to `.env`:

```env
LANGFUSE_ENABLED=true
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=https://cloud.langfuse.com
LANGFUSE_RELEASE=0.1.0
OBSERVABILITY_SAMPLE_RATE=1.0
```

3. Run the agent as usual:

```bash
uv run super-analyst chat
```

4. Open the Langfuse dashboard — each user turn appears as a trace named `super-analyst-turn`.

---

## Trace anatomy

```mermaid
flowchart TB
    turn[AGENT_super_analyst_turn] --> planner[CHAIN_planner]
    turn --> schema[CHAIN_schema_discovery]
    turn --> sql[CHAIN_generate_sql]
    turn --> exec[CHAIN_execute_mcp]
    turn --> format[CHAIN_format_response]
    turn --> chat[CHAIN_chat_response]
    planner --> llm1[LLM_auto_instrumented]
    sql --> llm2[LLM_auto_instrumented]
    schema --> mcp1[TOOL_list_objects]
    exec --> mcp2[TOOL_execute_sql]
```

| Span kind | Source | What it captures |
|-----------|--------|------------------|
| `AGENT` | `trace_turn()` | End-to-end turn latency, intent, outcome |
| `CHAIN` | Graph node wrappers | Per-node duration and key outputs |
| `TOOL` | `McpTools._call_tool()` | MCP tool name, redacted input, row counts / errors |
| `LLM` | OpenInference `LangChainInstrumentor` | Token usage, model cost, per-`ainvoke` latency |

Chat REPL turns share a `session_id` (auto-generated UUID, or set `OBSERVABILITY_SESSION_ID`).

---

## Metrics you can monitor

### Operational

| Metric | Where in Langfuse |
|--------|-------------------|
| P95/P99 total latency | Trace duration on `super-analyst-turn` |
| Node latency breakdown | Child `CHAIN`, `TOOL`, and `LLM` spans |
| Cost per completion | LLM span cost aggregation; filter traces with `outcome=success` score |
| DB error / timeout rate | `db_error` boolean score; `db_error_type` categorical score; `TOOL` spans with ERROR status |

### Behavioral

| Metric | Score / metadata |
|--------|------------------|
| Retries per query | `retry_count` (numeric) |
| Analytics path taken | `analytics_path_taken` (boolean) — did the agent reach SQL/MCP? |
| Circuit breaker hits | `max_retries_hit` (boolean) |
| Intent routing | `intent` in trace metadata |

### Quality (Langfuse UI evaluators)

Quality scoring runs **in Langfuse** (sampled LLM-as-judge), not inside the agent process.

The agent attaches evaluation context on each trace so you can configure managed evaluators in the Langfuse UI:

| Evaluator | Target observation | Map variables |
|-----------|-------------------|---------------|
| **Faithfulness** | `format_response` chain span | `input` ← raw query result summary; `output` ← `final_response` |
| **Answer relevance** | `super-analyst-turn` agent span | `input` ← `user_query`; `output` ← `final_response` |
| **Context relevance** | `execute_mcp` chain span | `input` ← `user_query`; `output` ← `sql_draft` |

Recommended: use [observation-level evaluators](https://langfuse.com/changelog/2026-02-13-observation-level-evals) with 10% sampling on production traffic.

---

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LANGFUSE_ENABLED` | `false` | Master switch |
| `LANGFUSE_PUBLIC_KEY` | — | Langfuse project public key |
| `LANGFUSE_SECRET_KEY` | — | Langfuse project secret key |
| `LANGFUSE_BASE_URL` | `https://cloud.langfuse.com` | API base (use your self-hosted URL if applicable) |
| `LANGFUSE_RELEASE` | `0.1.0` | Release tag for grouping traces |
| `OBSERVABILITY_SAMPLE_RATE` | `1.0` | Trace sampling rate (0.0–1.0) |
| `OBSERVABILITY_SESSION_ID` | auto UUID per process | Groups REPL turns into one Langfuse session |

See [configuration.md](configuration.md) for the full reference.

---

## Production checklist

- Set `OBSERVABILITY_SAMPLE_RATE` below `1.0` on high-volume deployments.
- Never commit `LANGFUSE_SECRET_KEY` — keep it in `.env` or your secret manager.
- SQL and large row payloads are truncated before export (`observability/redact.py`).
- Traces flush when a `ChatSession` ends; one-shot mode flushes on process exit.
- Configure Langfuse UI evaluators after you have representative production traces.

---

## Architecture

Implementation lives in `src/super_analyst/observability/`:

| Module | Role |
|--------|------|
| `bootstrap.py` | Langfuse client + OpenInference `LangChainInstrumentor` |
| `spans.py` | Agent / chain / tool span wrappers |
| `metadata.py` | Turn summary for trace metadata |
| `scores.py` | Deterministic scores (retries, errors, outcome) |
| `run_config.py` | Langfuse `CallbackHandler` on graph `astream` |
| `redact.py` | Truncate SQL and payloads |

---

## Related

- [operations.md](operations.md) — deployment and logging overview
- [configuration.md](configuration.md) — all environment variables
- [agent-workflow.md](agent-workflow.md) — graph nodes being traced
