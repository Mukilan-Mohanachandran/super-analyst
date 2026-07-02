"""Tests for observability bootstrap."""

from super_analyst.observability.bootstrap import (
    _reset_observability_state_for_tests,
    init_observability,
    is_observability_enabled,
)


def setup_function() -> None:
    _reset_observability_state_for_tests()


def test_init_disabled_by_default():
    from super_analyst.config import Settings

    init_observability(Settings(langfuse_enabled=False))
    assert is_observability_enabled() is False


def test_init_without_keys_stays_disabled():
    from super_analyst.config import Settings

    init_observability(
        Settings(
            langfuse_enabled=True,
            langfuse_public_key=None,
            langfuse_secret_key=None,
        )
    )
    assert is_observability_enabled() is False
