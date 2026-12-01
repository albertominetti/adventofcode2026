from pathlib import Path

import pytest

from aoclib.client import AoCClientError
from aoclib.download import download_day
from aoclib.templates import ensure_day_files


def test_successful_download_creates_input_and_stubs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("aoclib.download.fetch_input", lambda year, day, session: b"sample data\n")
    path, written = download_day(tmp_path, 2026, 1, "fake-session")
    assert written
    assert path.read_bytes() == b"sample data\n"
    assert (tmp_path / "day01/input_test.txt").read_bytes() == b""
    assert (tmp_path / "day01/main01p1.py").is_file()
    assert (tmp_path / "day01/main01p2.py").is_file()


@pytest.mark.parametrize(
    ("status", "message"),
    [(403, "HTTP 403"), (404, "not be unlocked yet")],
)
def test_http_errors_do_not_create_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, status: int, message: str
) -> None:
    def fail(year: int, day: int, session: str) -> bytes:
        raise AoCClientError(f"Input download failed with HTTP {status}. This puzzle may not be unlocked yet.")

    monkeypatch.setattr("aoclib.download.fetch_input", fail)
    with pytest.raises(AoCClientError, match=message):
        download_day(tmp_path, 2026, 1, "fake-session")
    assert not (tmp_path / "day01/input.txt").exists()


def test_existing_nonempty_input_is_not_overwritten(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    folder = tmp_path / "day01"
    folder.mkdir()
    input_path = folder / "input.txt"
    input_path.write_text("keep me", encoding="utf-8")
    monkeypatch.setattr(
        "aoclib.download.fetch_input",
        lambda *args: pytest.fail("Should not make an HTTP request for an existing input"),
    )
    path, written = download_day(tmp_path, 2026, 1, "fake-session")
    assert not written
    assert path == input_path.resolve()
    assert input_path.read_text(encoding="utf-8") == "keep me"
    assert (folder / "main01p1.py").is_file()


def test_force_replaces_existing_input_and_preserves_existing_stubs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = tmp_path / "day01"
    folder.mkdir()
    (folder / "input.txt").write_text("old", encoding="utf-8")
    (folder / "main01p1.py").write_text("custom", encoding="utf-8")
    monkeypatch.setattr("aoclib.download.fetch_input", lambda *args: b"new\n")
    path, written = download_day(tmp_path, 2026, 1, "fake-session", force=True)
    assert written
    assert path.read_bytes() == b"new\n"
    assert (folder / "main01p1.py").read_text(encoding="utf-8") == "custom"


def test_template_starter_uses_environment_input(tmp_path: Path) -> None:
    ensure_day_files(tmp_path, 3)
    source = (tmp_path / "day03/main03p1.py").read_text(encoding="utf-8")
    assert 'os.environ.get("AOC_INPUT", "input_test.txt")' in source
    assert "def solve(input_text: str) -> str:" in source
    assert "TODO" in source
