"""Response formatting node."""

from __future__ import annotations

import json

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from super_analyst.prompts.response import (
    ERROR_SECTION,
    RESPONSE_SYSTEM,
    RESPONSE_USER,
    TIMEOUT_GUIDANCE,
)
from super_analyst.state import AgentState


def create_format_response_node(llm: BaseChatModel):
    async def format_response(state: AgentState) -> dict:
        raw_result = state.get("raw_result")
        db_error = state.get("db_error")
        error_section = ""

        if db_error and not raw_result:
            timeout_guidance = ""
            if state.get("error_type") == "timeout":
                timeout_guidance = TIMEOUT_GUIDANCE
            error_section = ERROR_SECTION.format(
                error_type=state.get("error_type") or "other",
                db_error=db_error,
                timeout_guidance=timeout_guidance,
            )
            raw_json = "null"
        else:
            raw_json = json.dumps(raw_result, default=str)[:8000]

        messages = [
            SystemMessage(content=RESPONSE_SYSTEM),
            HumanMessage(
                content=RESPONSE_USER.format(
                    chat_history=state.get("chat_history") or "(no prior conversation)",
                    user_query=state["user_query"],
                    sql_draft=state.get("sql_draft", ""),
                    raw_result=raw_json,
                    error_section=error_section,
                )
            ),
        ]
        response = await llm.ainvoke(messages)
        text = str(response.content)
        return {
            "final_response": text,
            "messages": [
                HumanMessage(content=state["user_query"]),
                AIMessage(content=text),
            ],
        }

    return format_response
