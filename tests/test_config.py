from pathlib import Path

import pytest

from aoclib.config import SessionError, resolve_session


def test_session_resolution_precedence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / ".env").write_text("AOC_SESSION=dotenv-value\n", encoding="utf-8")
    monkeypatch.setenv("AOC_SESSION", "environment-value")
    assert resolve_session(tmp_path) == "environment-value"

    monkeypatch.delenv("AOC_SESSION")
    assert resolve_session(tmp_path) == "dotenv-value"


def test_missing_environment_and_dotenv_session_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AOC_SESSION", raising=False)
    with pytest.raises(SessionError, match="No Advent of Code session found"):
        resolve_session(tmp_path)
