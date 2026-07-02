"""Tests for chat memory helpers."""

from super_analyst.chat.memory import ChatTurn, append_turn, format_history


def test_format_history_empty():
    assert format_history([]) == "(no prior conversation)"


def test_format_history_includes_roles():
    turns = [
        ChatTurn(role="user", content="How many violations?"),
        ChatTurn(role="assistant", content="1,247 violations", sql="SELECT COUNT(*) ..."),
    ]
    text = format_history(turns)
    assert "User: How many violations?" in text
    assert "Assistant: 1,247 violations" in text
    assert "SQL used:" in text


def test_append_turn_caps_history():
    turns: list[ChatTurn] = []
    for i in range(15):
        turns = append_turn(
            turns,
            user_query=f"q{i}",
            assistant_response=f"a{i}",
            max_turns=3,
        )
    assert len(turns) == 6
