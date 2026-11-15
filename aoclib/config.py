"""Credential configuration and session-cookie resolution."""

from __future__ import annotations

import os
import re
from pathlib import Path

from dotenv import dotenv_values

SESSION_PATTERN = re.compile(r"session=([a-f0-9]+)")


class SessionError(RuntimeError):
    """Raised when an Advent of Code session cookie cannot be resolved."""


def resolve_session(root: Path | None = None) -> str:
    """Resolve the AoC session in environment, dotenv, then legacy cookie order."""
    project_root = (root or Path.cwd()).resolve()
    environment_value = os.environ.get("AOC_SESSION", "").strip()
    if environment_value:
        return environment_value

    env_path = project_root / ".env"
    if env_path.is_file():
        dotenv_value = dotenv_values(env_path).get("AOC_SESSION")
        if dotenv_value and dotenv_value.strip():
            return dotenv_value.strip()

    cookie_path = project_root / "cookies.txt"
    if cookie_path.is_file():
        match = SESSION_PATTERN.search(cookie_path.read_text(encoding="utf-8"))
        if match:
            return match.group(1)

    raise SessionError(
        "No Advent of Code session found. Set AOC_SESSION, add it to .env, "
        "or place a legacy session cookie in cookies.txt."
    )
