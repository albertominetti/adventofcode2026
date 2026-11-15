"""Run and time a day/part solution in its day directory."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from .days import validate_day


class SolutionNotFoundError(FileNotFoundError):
    """Raised when a requested day folder or solution file is missing."""


def solution_path(root: Path, day: int, part: int) -> Path:
    """Return the validated solution path for the requested day and part."""
    validate_day(day)
    if part not in (1, 2):
        raise ValueError("Part must be 1 or 2.")
    folder = root / f"day{day:02d}"
    path = folder / f"main{day:02d}p{part}.py"
    if not folder.is_dir():
        raise SolutionNotFoundError(f"Day folder is missing: {folder}")
    if not path.is_file():
        raise SolutionNotFoundError(f"Solution file is missing: {path}")
    return path


def run_solution(root: Path, day: int, part: int, test: bool = False) -> int:
    """Run a solution, stream its output, print elapsed time, and return status."""
    path = solution_path(root, day, part)
    environment = os.environ.copy()
    environment["AOC_INPUT"] = "input_test.txt" if test else "input.txt"
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            [sys.executable, path.name],
            cwd=path.parent,
            env=environment,
            check=False,
        )
        exit_code = completed.returncode
    except OSError as exc:
        raise RuntimeError(f"Could not start {path}: {exc}") from exc
    elapsed = time.perf_counter() - started
    print(
        f"part {part} finished in {elapsed:.2f}s (exit code {exit_code})",
        flush=True,
    )
    return exit_code
