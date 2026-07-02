"""In-session conversation memory helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage


@dataclass
class ChatTurn:
    role: str
    content: str
    sql: str | None = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


def format_history(turns: list[ChatTurn], max_turns: int = 6) -> str:
    """Compact text block for prompt injection."""
    if not turns:
        return "(no prior conversation)"
    recent = turns[-max_turns:]
    lines: list[str] = []
    for turn in recent:
        prefix = "User" if turn.role == "user" else "Assistant"
        line = f"{prefix}: {turn.content}"
        if turn.sql and turn.role == "assistant":
            line += f"\n  SQL used: {turn.sql[:200]}"
        lines.append(line)
    return "\n".join(lines)


def turns_to_messages(turns: list[ChatTurn]) -> list[BaseMessage]:
    messages: list[BaseMessage] = []
    for turn in turns:
        if turn.role == "user":
            messages.append(HumanMessage(content=turn.content))
        else:
            messages.append(AIMessage(content=turn.content))
    return messages


def append_turn(
    turns: list[ChatTurn],
    *,
    user_query: str,
    assistant_response: str,
    sql: str | None = None,
    max_turns: int = 10,
) -> list[ChatTurn]:
    turns.append(ChatTurn(role="user", content=user_query))
    turns.append(ChatTurn(role="assistant", content=assistant_response, sql=sql))
    if len(turns) > max_turns * 2:
        return turns[-(max_turns * 2) :]
    return turns
