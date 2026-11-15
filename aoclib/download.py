"""Download orchestration and safe local input handling."""

from __future__ import annotations

from pathlib import Path

from .client import fetch_input
from .days import validate_day
from .templates import ensure_day_files


def download_day(
    root: Path,
    year: int,
    day: int,
    session: str,
    force: bool = False,
) -> tuple[Path, bool]:
    """Download an input without replacing existing non-empty data by default."""
    validate_day(day)
    folder = root / f"day{day:02d}"
    input_path = folder / "input.txt"
    if input_path.is_file() and input_path.stat().st_size > 0 and not force:
        ensure_day_files(root, day)
        return input_path.resolve(), False

    content = fetch_input(year, day, session)
    if not content.strip():
        raise RuntimeError("The server returned an empty input; no file was written.")

    ensure_day_files(root, day)
    temporary_path = input_path.with_suffix(".txt.tmp")
    try:
        temporary_path.write_bytes(content)
        temporary_path.replace(input_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return input_path.resolve(), True
