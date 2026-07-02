"""MCP session lifecycle for stdio and streamable-http transports."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from super_analyst.config import Settings


def _stdio_server_params(settings: Settings) -> StdioServerParameters:
    return StdioServerParameters(
        command="uv",
        args=[
            "run",
            "--directory",
            settings.mcp_server_dir,
            "psql-mcp",
            "--access-mode=restricted",
        ],
        env=settings.mcp_subprocess_env(),
    )


@asynccontextmanager
async def mcp_session(settings: Settings) -> AsyncIterator[ClientSession]:
    """Open an MCP client session using the configured transport."""
    if settings.mcp_transport == "stdio":
        params = _stdio_server_params(settings)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                yield session
    else:
        try:
            from mcp.client.streamable_http import streamable_http_client
        except ImportError:
            from mcp.client.streamable_http import streamablehttp_client as streamable_http_client  # type: ignore

        timeout = httpx.Timeout(settings.mcp_call_timeout_sec or 35.0, read=300.0)
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as http_client:
            async with streamable_http_client(
                settings.mcp_http_url,
                http_client=http_client,
            ) as streams:
                if len(streams) == 3:
                    read, write, _ = streams
                else:
                    read, write = streams
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    yield session


async def list_available_tools(session: ClientSession) -> list[str]:
    result = await session.list_tools()
    return [tool.name for tool in result.tools]
