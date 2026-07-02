"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: Literal["openai", "anthropic"] = Field(
        default="openai", validation_alias="LLM_PROVIDER"
    )
    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    anthropic_api_key: str | None = Field(default=None, validation_alias="ANTHROPIC_API_KEY")
    openai_model: str = Field(default="gpt-4o", validation_alias="OPENAI_MODEL")
    anthropic_model: str = Field(
        default="claude-sonnet-4-20250514", validation_alias="ANTHROPIC_MODEL"
    )

    mcp_transport: Literal["stdio", "streamable-http"] = Field(
        default="stdio", validation_alias="MCP_TRANSPORT"
    )
    database_uri: str | None = Field(default=None, validation_alias="DATABASE_URI")
    mcp_server_dir: str = Field(
        default=r"C:\Users\mukil\Desktop\custom-psql-mcp-server",
        validation_alias="MCP_SERVER_DIR",
    )
    mcp_http_url: str = Field(
        default="http://localhost:8000/mcp", validation_alias="MCP_HTTP_URL"
    )
    allowed_schemas: str = Field(default="public", validation_alias="ALLOWED_SCHEMAS")
    access_mode: str = Field(default="restricted", validation_alias="ACCESS_MODE")

    max_sql_retries: int = Field(default=3, ge=0, validation_alias="MAX_SQL_RETRIES")
    query_timeout_sec: float = Field(default=30.0, ge=1.0, validation_alias="QUERY_TIMEOUT_SEC")
    mcp_call_timeout_sec: float | None = Field(
        default=None, validation_alias="MCP_CALL_TIMEOUT_SEC"
    )
    agent_graph_timeout_sec: float = Field(
        default=120.0, ge=1.0, validation_alias="AGENT_GRAPH_TIMEOUT_SEC"
    )
    chat_history_max_turns: int = Field(
        default=10, ge=1, validation_alias="CHAT_HISTORY_MAX_TURNS"
    )
    chat_verbose: bool = Field(default=True, validation_alias="CHAT_VERBOSE")

    langfuse_enabled: bool = Field(default=False, validation_alias="LANGFUSE_ENABLED")
    langfuse_public_key: str | None = Field(default=None, validation_alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str | None = Field(default=None, validation_alias="LANGFUSE_SECRET_KEY")
    langfuse_base_url: str = Field(
        default="https://cloud.langfuse.com", validation_alias="LANGFUSE_BASE_URL"
    )
    langfuse_release: str = Field(default="0.1.0", validation_alias="LANGFUSE_RELEASE")
    observability_sample_rate: float = Field(
        default=1.0, ge=0.0, le=1.0, validation_alias="OBSERVABILITY_SAMPLE_RATE"
    )
    observability_session_id: str | None = Field(
        default=None, validation_alias="OBSERVABILITY_SESSION_ID"
    )

    @model_validator(mode="after")
    def set_mcp_call_timeout_default(self) -> Settings:
        if self.mcp_call_timeout_sec is None:
            self.mcp_call_timeout_sec = self.query_timeout_sec + 5.0
        return self

    def mcp_subprocess_env(self) -> dict[str, str]:
        env: dict[str, str] = {
            "ACCESS_MODE": self.access_mode,
            "ALLOWED_SCHEMAS": self.allowed_schemas,
            "QUERY_TIMEOUT_SEC": str(int(self.query_timeout_sec)),
        }
        if self.database_uri:
            env["DATABASE_URI"] = self.database_uri
        return env


@lru_cache
def get_settings() -> Settings:
    return Settings()
