"""Planner node — classifies intent and decides if schema discovery is needed."""

from __future__ import annotations

import json
import re

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from super_analyst.nodes.intent_heuristics import refine_intent
from super_analyst.prompts.planner import PLANNER_SYSTEM, PLANNER_USER
from super_analyst.state import AgentState

VALID_INTENTS = frozenset({"analytics", "conversational", "meta", "off_scope"})


def parse_planner_response(content: str, *, has_cached_schema: bool) -> dict:
    plan = content
    intent = "analytics"
    needs_schema = not has_cached_schema

    try:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            parsed = json.loads(match.group())
            plan = parsed.get("plan", content)
            raw_intent = str(parsed.get("intent", "analytics")).lower()
            if raw_intent in VALID_INTENTS:
                intent = raw_intent
            if intent == "analytics":
                needs_schema = bool(parsed.get("needs_schema", needs_schema))
            else:
                needs_schema = False
    except (json.JSONDecodeError, AttributeError):
        needs_schema = not has_cached_schema

    return {"plan": plan, "needs_schema": needs_schema, "intent": intent}


def create_planner_node(llm: BaseChatModel):
    async def planner(state: AgentState) -> dict:
        has_cached_schema = bool(state.get("schema_context"))
        messages = [
            SystemMessage(
                content=PLANNER_SYSTEM.format(
                    has_cached_schema="yes" if has_cached_schema else "no"
                )
            ),
            HumanMessage(
                content=PLANNER_USER.format(
                    chat_history=state.get("chat_history") or "(no prior conversation)",
                    user_query=state["user_query"],
                )
            ),
        ]
        response = await llm.ainvoke(messages)
        chat_history = state.get("chat_history") or "(no prior conversation)"
        result = parse_planner_response(str(response.content), has_cached_schema=has_cached_schema)
        result = refine_intent(
            state["user_query"],
            chat_history,
            result,
            has_cached_schema=has_cached_schema,
        )

        # Re-check follow-up keywords against user query for cached schema skip
        if (
            result["intent"] == "analytics"
            and has_cached_schema
            and result["needs_schema"]
        ):
            lowered = state["user_query"].lower()
            if any(
                kw in lowered
                for kw in ("new table", "different table", "other schema", "what tables")
            ):
                result["needs_schema"] = True
            else:
                result["needs_schema"] = False

        return result

    return planner
