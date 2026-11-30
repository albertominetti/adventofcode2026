"""Credential configuration and session-cookie resolution."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import dotenv_values


class SessionError(RuntimeError):
    """Raised when an Advent of Code session cookie cannot be resolved."""


def resolve_session(root: Path | None = None) -> str:
    """Resolve the AoC session from the environment, then the project dotenv file."""
    project_root = (root or Path.cwd()).resolve()
    environment_value = os.environ.get("AOC_SESSION", "").strip()
    if environment_value:
        return environment_value

    env_path = project_root / ".env"
    if env_path.is_file():
        dotenv_value = dotenv_values(env_path).get("AOC_SESSION")
        if dotenv_value and dotenv_value.strip():
            return dotenv_value.strip()

    raise SessionError(
        "No Advent of Code session found. Set AOC_SESSION or add it to .env."
    )
