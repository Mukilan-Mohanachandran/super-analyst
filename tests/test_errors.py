"""Tests for error formatting."""

from super_analyst.errors import format_user_error, unwrap_exception


class FakeRateLimitError(Exception):
    pass


def test_unwrap_single_exception_group():
    inner = ValueError("root cause")
    group = ExceptionGroup("wrapper", [inner])
    assert unwrap_exception(group) is inner


def test_format_openai_quota_error():
    exc = FakeRateLimitError(
        "Error code: 429 - {'error': {'code': 'insufficient_quota', 'message': 'quota exceeded'}}"
    )
    message = format_user_error(exc)
    assert "quota exceeded" in message.lower() or "OpenAI API quota" in message
