# Agent Workflow

LangGraph node behavior, routing, and self-correction for **super-analyst v0.1.0**.

## Node pipeline (analytics)

```
planner → [schema_discovery] → generate_sql → execute_mcp → format_response
                              ↑___________________|  (retry on error)
```

### planner

- LLM classifies `intent` (`analytics`, `conversational`, `meta`, `off_scope`)
- Sets `needs_schema` for analytics queries
- Intent heuristics override obvious misclassifications (table listing, data follow-ups, off-scope creative requests)

### schema_discovery

Deterministic MCP sequence:

```
list_schemas → list_objects → get_object_details (matched tables)
→ get_table_relationships (if JOINs likely) → sample_rows (preview)
```

Output: compact `schema_context` string cached in `ChatSession`.

### generate_sql

- PostGIS-aware read-only SELECT generation
- On retry: injects `db_error` and type-specific fix instructions
- Proactive guardrails: LIMIT, date bounds, early spatial filters

### execute_mcp

- Calls `execute_sql` with client-side `asyncio.timeout`
- On failure: sets `db_error`, `error_type`, increments `retry_count`

### format_response

- LLM converts `raw_result` JSON to natural language
- On exhausted retries: explains failure with timeout-specific guidance

### chat_response (fast path)

- Single LLM call for `conversational`, `meta`, and `off_scope` intents
- No MCP, no SQL
- `off_scope` uses a refusal prompt (poems, jokes, general knowledge, etc.)

---

## Conditional routing

### After planner (`graph.py`)

```python
if intent in ("conversational", "meta", "off_scope"):
    → chat_response
elif needs_schema:
    → schema_discovery
else:
    → generate_sql
```

### After execute_mcp

```python
if db_error and retry_count < MAX_SQL_RETRIES:
    → generate_sql  # self-correction
else:
    → format_response
```

---

## Self-correction

| `error_type` | Retry guidance to LLM |
|--------------|----------------------|
| `column_error` | Fix invalid table/column names using schema context |
| `timeout` | Simplify: add LIMIT, narrow dates, spatial filters early |
| `other` | General SQL debug from error message |

Default: `MAX_SQL_RETRIES=3`.

---

## Query timeout protection (five layers)

| Layer | Mechanism | Config |
|-------|-----------|--------|
| 1. MCP server | `SafeSqlDriver` kills long queries | `QUERY_TIMEOUT_SEC` (forwarded to MCP) |
| 2. Agent client | `asyncio.timeout` around `call_tool` | `MCP_CALL_TIMEOUT_SEC` |
| 3. Self-correction | Timeout errors retry with simplify guidance | `MAX_SQL_RETRIES` |
| 4. SQL prompt | Proactive LIMIT, date bounds, spatial filters | (prompt engineering) |
| 5. Graph | Hard cap on total workflow time | `AGENT_GRAPH_TIMEOUT_SEC` |

### Tuning guidance

- Raise `QUERY_TIMEOUT_SEC` only when queries are legitimately slow and optimized
- Keep `MCP_CALL_TIMEOUT_SEC` slightly above `QUERY_TIMEOUT_SEC` (default +5s)
- Raise `AGENT_GRAPH_TIMEOUT_SEC` if you increase retries and query timeout

---

## Intent heuristics

`src/super_analyst/nodes/intent_heuristics.py` provides regex overrides:

- Table/schema listing → force `analytics`
- "did you retrieve that?" after a data request → force `analytics`
- Poems, jokes, stories, and similar creative requests → force `off_scope`
- True meta ("what tools do you have") → keep `meta`

Heuristics run after LLM planner output.

---

## Example traces

### Analytics: "count helmet violations today"

```
planner       → intent=analytics, needs_schema=true
schema_discovery → list_objects, get_object_details, ...
generate_sql  → SELECT COUNT(*) FROM public.violation_master ...
execute_mcp   → 1 row, 2080ms
format_response → "232,142 violations today..."
```

### Conversational: "hey how are you"

```
planner       → intent=conversational
chat_response → "Hello! Ask me a data question..."
```

### Off-scope: "tell me a poem"

```
planner       → intent=off_scope
chat_response → polite refusal + redirect to data questions
```

### Retry on timeout

```
execute_mcp   → timeout (attempt 1)
generate_sql  → simplified query with bounded date range
execute_mcp   → success (attempt 2)
format_response → answer
```
