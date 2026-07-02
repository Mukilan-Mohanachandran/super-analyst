"""Initialize Langfuse + OpenInference instrumentation."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from super_analyst.config import Settings

_initialized = False
_enabled = False


def is_observability_enabled() -> bool:
    return _enabled


def init_observability(settings: Settings | None = None) -> None:
    """Idempotent setup for Langfuse OTel export and LangChain auto-instrumentation."""
    global _initialized, _enabled
    if _initialized:
        return

    from super_analyst.config import get_settings

    settings = settings or get_settings()
    _initialized = True
    _enabled = False

    if not settings.langfuse_enabled:
        return
    if not settings.langfuse_public_key or not settings.langfuse_secret_key:
        return

    from langfuse import Langfuse
    from openinference.instrumentation.langchain import LangChainInstrumentor
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider

    Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        base_url=settings.langfuse_base_url,
        tracing_enabled=True,
        sample_rate=settings.observability_sample_rate,
        release=settings.langfuse_release,
    )

    provider = trace.get_tracer_provider()
    if isinstance(provider, TracerProvider):
        LangChainInstrumentor().instrument(tracer_provider=provider)

    from super_analyst.observability.run_config import _callback_handler

    _callback_handler.cache_clear()
    _enabled = True


def flush_observability() -> None:
    if not _enabled:
        return
    from langfuse import get_client

    get_client().flush()


def shutdown_observability() -> None:
    if not _enabled:
        return
    from langfuse import get_client

    get_client().shutdown()


def _reset_observability_state_for_tests() -> None:
    """Test-only reset of module globals."""
    global _initialized, _enabled
    _initialized = False
    _enabled = False
