"""Shared pytest fixtures."""

from __future__ import annotations

import pytest

from super_analyst.config import get_settings


@pytest.fixture(autouse=True)
def _reset_observability_globals() -> None:
    from super_analyst.observability.bootstrap import _reset_observability_state_for_tests
    from super_analyst.observability.run_config import _callback_handler

    _reset_observability_state_for_tests()
    _callback_handler.cache_clear()
    get_settings.cache_clear()
    yield
    _reset_observability_state_for_tests()
    _callback_handler.cache_clear()
    get_settings.cache_clear()
