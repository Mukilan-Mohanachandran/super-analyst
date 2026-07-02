"""LangGraph run config for Langfuse callback correlation."""

from __future__ import annotations

import uuid
from functools import lru_cache

from super_analyst.observability.bootstrap import is_observability_enabled

_session_id: str | None = None


def get_session_id(configured: str | None = None) -> str:
    global _session_id
    if configured:
        _session_id = configured
    if _session_id is None:
        _session_id = str(uuid.uuid4())
    return _session_id


@lru_cache(maxsize=1)
def _callback_handler() -> object | None:
    if not is_observability_enabled():
        return None
    from langfuse.langchain import CallbackHandler

    return CallbackHandler()


def build_run_config(session_id: str) -> dict:
    if not is_observability_enabled():
        return {}
    handler = _callback_handler()
    if handler is None:
        return {}
    return {
        "callbacks": [handler],
        "run_name": "super-analyst-turn",
        "metadata": {"langfuse_session_id": session_id},
    }
