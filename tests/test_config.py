from pathlib import Path

import pytest

from aoclib.config import SessionError, resolve_session


def test_session_resolution_precedence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / ".env").write_text("AOC_SESSION=dotenv-value\n", encoding="utf-8")
    (tmp_path / "cookies.txt").write_text("session=abcdef123456\n", encoding="utf-8")
    monkeypatch.setenv("AOC_SESSION", "environment-value")
    assert resolve_session(tmp_path) == "environment-value"

    monkeypatch.delenv("AOC_SESSION")
    assert resolve_session(tmp_path) == "dotenv-value"

    (tmp_path / ".env").unlink()
    assert resolve_session(tmp_path) == "abcdef123456"


def test_missing_session_has_clear_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("AOC_SESSION", raising=False)
    with pytest.raises(SessionError, match="No Advent of Code session found"):
        resolve_session(tmp_path)
