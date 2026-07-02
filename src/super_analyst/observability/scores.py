"""Push deterministic operational and behavioral scores to Langfuse."""

from __future__ import annotations

from typing import Any

from super_analyst.state import AgentState


def emit_turn_scores(
    client: Any,
    *,
    trace_id: str | None,
    metadata: dict[str, Any],
    state: AgentState,
) -> None:
    if not trace_id:
        return

    retry_count = metadata.get("retry_count", 0)
    client.create_score(
        name="retry_count",
        value=float(retry_count),
        trace_id=trace_id,
        data_type="NUMERIC",
    )
    client.create_score(
        name="db_error",
        value=1.0 if metadata.get("outcome") == "db_error" else 0.0,
        trace_id=trace_id,
        data_type="BOOLEAN",
    )
    client.create_score(
        name="max_retries_hit",
        value=1.0 if metadata.get("max_retries_hit") else 0.0,
        trace_id=trace_id,
        data_type="BOOLEAN",
    )
    client.create_score(
        name="analytics_path_taken",
        value=1.0 if metadata.get("analytics_path_taken") else 0.0,
        trace_id=trace_id,
        data_type="BOOLEAN",
    )
    client.create_score(
        name="total_latency_ms",
        value=float(metadata.get("total_latency_ms", 0)),
        trace_id=trace_id,
        data_type="NUMERIC",
    )

    outcome = metadata.get("outcome")
    if outcome:
        client.create_score(
            name="outcome",
            value=str(outcome),
            trace_id=trace_id,
            data_type="CATEGORICAL",
        )

    error_type = metadata.get("db_error_type")
    if error_type:
        client.create_score(
            name="db_error_type",
            value=str(error_type),
            trace_id=trace_id,
            data_type="CATEGORICAL",
        )

    # Evaluation context for Langfuse UI LLM-as-judge evaluators
    if state.get("final_response"):
        client.create_score(
            name="eval_context",
            value="attached",
            trace_id=trace_id,
            data_type="CATEGORICAL",
            comment=_eval_context_comment(state),
        )


def _eval_context_comment(state: AgentState) -> str:
    parts = [
        f"user_query={state.get('user_query', '')[:500]}",
        f"sql_draft={state.get('sql_draft', '')[:500]}",
        f"final_response={state.get('final_response', '')[:500]}",
    ]
    raw = state.get("raw_result")
    if isinstance(raw, dict):
        parts.append(f"raw_result_row_count={raw.get('row_count')}")
    return " | ".join(parts)
