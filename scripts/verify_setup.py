#!/usr/bin/env python3
"""Verify super-analyst local setup without calling LLM or MCP."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check(name: str, ok: bool, detail: str = "") -> bool:
    status = "OK" if ok else "FAIL"
    line = f"  [{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def _env_has_key(env_text: str, key: str) -> bool:
    for line in env_text.splitlines():
        line = line.strip()
        if line.startswith("#") or "=" not in line:
            continue
        k, _, val = line.partition("=")
        if k.strip() == key and val.strip():
            return True
    return False


def main() -> int:
    print("super-analyst setup verification\n")
    all_ok = True

    v = sys.version_info
    all_ok &= check("Python 3.12+", v >= (3, 12), f"{v.major}.{v.minor}.{v.micro}")

    env_path = ROOT / ".env"
    all_ok &= check(".env file", env_path.exists(), "copy from .env.example")

    if env_path.exists():
        env_text = env_path.read_text(encoding="utf-8")
        for key in ("DATABASE_URI", "MCP_SERVER_DIR"):
            all_ok &= check(f"env {key}", _env_has_key(env_text, key), "set in .env")
        has_llm = _env_has_key(env_text, "OPENAI_API_KEY") or _env_has_key(
            env_text, "ANTHROPIC_API_KEY"
        )
        all_ok &= check("LLM API key", has_llm, "OPENAI_API_KEY or ANTHROPIC_API_KEY")

    try:
        from super_analyst.config import get_settings

        get_settings.cache_clear()
        settings = get_settings()
        mcp_dir = Path(settings.mcp_server_dir)
        all_ok &= check("MCP_SERVER_DIR exists", mcp_dir.is_dir(), str(mcp_dir))
    except Exception as exc:
        all_ok &= check("settings load", False, str(exc))

    try:
        import super_analyst  # noqa: F401

        all_ok &= check("package import", True)
    except ImportError as exc:
        all_ok &= check("package import", False, str(exc))

    print()
    if all_ok:
        print("All checks passed. Run: uv run super-analyst chat")
        return 0
    print("Some checks failed. See docs/getting-started.md")
    return 1


if __name__ == "__main__":
    sys.exit(main())
