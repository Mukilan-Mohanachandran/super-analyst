"""Heuristic intent refinement for planner output."""

from __future__ import annotations

import re

# Database / schema introspection — always analytics, never meta
ANALYTICS_PATTERNS = [
    r"\btable names?\b",
    r"\blist\b.*\btables?\b",
    r"\btables?\b.*\blist\b",
    r"\bavailable tables?\b",
    r"\bshow\b.*\btables?\b",
    r"\bwhat tables?\b",
    r"\ball tables?\b",
    r"\btable names?\b",
    r"\bcolumns?\b",
    r"\bdescribe\b.*\btable\b",
    r"\bschema\b",
    r"\bcount\b",
    r"\bhow many\b",
    r"\bviolations?\b",
    r"\baggregat",
    r"\bsum\b",
    r"\baverage\b",
    r"\btoday\b",
    r"\byesterday\b",
    r"\blast (week|month|year)\b",
    r"\bfrom\b.*\btable\b",
    r"\bretrieve\b.*\b(data|tables?|results?)\b",
    r"\bget\b.*\b(data|tables?|count)\b",
    r"\btell me about\b.*\btable\b",
]

# About the agent itself — meta only when no analytics patterns match
META_PATTERNS = [
    r"\bwhat tools?\b",
    r"\bwhat can you do\b",
    r"\bhow do you work\b",
    r"\byour capabilities\b",
    r"\bchat commands?\b",
    r"\bwho are you\b",
]

# Follow-ups after a failed or pending data request
FOLLOWUP_RETRY_PATTERNS = [
    r"\bdid you (get|retrieve|fetch|find|run)\b",
    r"\bhave you (got|retrieved|fetched|found)\b",
    r"\bwhat about (the |my )?(results?|data|answer|tables?)\b",
    r"\btry again\b",
    r"\byou didn'?t\b",
    r"\bstill waiting\b",
    r"\bany update\b",
]

PRIOR_DATA_TOPIC_PATTERNS = [
    r"\btable",
    r"\bschema",
    r"\bviolations?\b",
    r"\bcount\b",
    r"\bretrieve\b",
    r"\blist\b",
]

# Creative or general requests outside database analysis
OFF_SCOPE_PATTERNS = [
    r"\bpoem\b",
    r"\bpoetry\b",
    r"\bjoke\b",
    r"\bhaiku\b",
    r"\briddle\b",
    r"\bstory\b",
    r"\brecipe\b",
    r"\bweather\b",
    r"\btranslate\b",
    r"\bwrite (me )?a (poem|joke|story|song|haiku)\b",
    r"\btell me a (poem|joke|story|song|haiku|riddle)\b",
    r"\bgeneral knowledge\b",
    r"\bwho (is|was) (the )?(president|king|queen)\b",
    r"\bhelp (me )?with (python|javascript|java|coding|homework)\b",
]


def _matches(patterns: list[str], text: str) -> bool:
    return any(re.search(p, text, re.I) for p in patterns)


def looks_like_analytics_query(user_query: str) -> bool:
    return _matches(ANALYTICS_PATTERNS, user_query)


def looks_like_meta_query(user_query: str) -> bool:
    return _matches(META_PATTERNS, user_query)


def looks_like_off_scope_query(user_query: str) -> bool:
    return _matches(OFF_SCOPE_PATTERNS, user_query)


def looks_like_data_followup(user_query: str, chat_history: str) -> bool:
    if not _matches(FOLLOWUP_RETRY_PATTERNS, user_query):
        return False
    combined = f"{chat_history}\n{user_query}".lower()
    return _matches(PRIOR_DATA_TOPIC_PATTERNS, combined)


def refine_intent(
    user_query: str,
    chat_history: str,
    result: dict,
    *,
    has_cached_schema: bool,
) -> dict:
    """Override LLM intent when query clearly requires database access."""
    query = user_query.lower()
    history = chat_history.lower()

    if looks_like_analytics_query(query):
        result = {**result, "intent": "analytics"}
        if not has_cached_schema or _matches(
            [r"\btable", r"\bschema", r"\blist\b.*\btables?\b", r"\bavailable tables?\b"],
            query,
        ):
            result["needs_schema"] = True
        return result

    if looks_like_data_followup(query, history):
        result = {**result, "intent": "analytics", "needs_schema": not has_cached_schema}
        return result

    if looks_like_off_scope_query(query) and not looks_like_meta_query(query):
        result = {**result, "intent": "off_scope", "needs_schema": False}
        return result

    if result.get("intent") == "meta" and not looks_like_meta_query(query):
        # LLM said meta but query isn't clearly about agent capabilities
        if _matches(PRIOR_DATA_TOPIC_PATTERNS, query):
            result = {**result, "intent": "analytics", "needs_schema": not has_cached_schema}

    return result
