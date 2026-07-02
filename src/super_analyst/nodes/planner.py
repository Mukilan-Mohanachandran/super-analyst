"""Planner node — decides if schema discovery is needed."""

from __future__ import annotations

import json
import re

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from super_analyst.prompts.planner import PLANNER_SYSTEM, PLANNER_USER
from super_analyst.state import AgentState


def create_planner_node(llm: BaseChatModel):
    async def planner(state: AgentState) -> dict:
        messages = [
            SystemMessage(content=PLANNER_SYSTEM),
            HumanMessage(content=PLANNER_USER.format(user_query=state["user_query"])),
        ]
        response = await llm.ainvoke(messages)
        content = str(response.content)
        plan = content
        needs_schema = True

        try:
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if match:
                parsed = json.loads(match.group())
                plan = parsed.get("plan", content)
                needs_schema = bool(parsed.get("needs_schema", True))
        except (json.JSONDecodeError, AttributeError):
            needs_schema = True

        return {"plan": plan, "needs_schema": needs_schema}

    return planner
