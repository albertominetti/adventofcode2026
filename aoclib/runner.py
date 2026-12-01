"""Run a day/part solution and expose the string answer it returns."""

from __future__ import annotations

import importlib.util
import os
import re
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Callable

from .days import validate_day

TEST_INPUT = "input_test.txt"
OFFICIAL_INPUT = "input.txt"

SOLUTION_NAME = re.compile(r"^main(\d{2})p([12])\.py$")


class SolutionNotFoundError(FileNotFoundError):
    """Raised when a requested day folder, solution, or input file is missing."""


def parse_solution_path(path: Path) -> tuple[int, int]:
    """Derive ``(day, part)`` from a ``dayNN/mainNNpP.py`` path."""
    match = SOLUTION_NAME.match(path.name)
    if match is None:
        raise ValueError(
            f"{path.name} is not named mainNNpP.py; pass DAY and PART explicitly."
        )
    day, part = int(match.group(1)), int(match.group(2))
    validate_day(day)
    if path.parent.name != f"day{day:02d}":
        raise ValueError(
            f"{path.name} must be inside day{day:02d}/, found {path.parent.name}."
        )
    return day, part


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


def _load_solution(path: Path) -> ModuleType:
    """Import a solution file without running its ``__main__`` block."""
    name = f"_aoc_solution_{path.stem}"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load solution: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _solve_callable(module: ModuleType, path: Path) -> Callable[[str], str]:
    """Return the required ``solve(input_text) -> str`` entry point."""
    solve = getattr(module, "solve", None)
    if not callable(solve):
        raise RuntimeError(
            f"{path.name} must define solve(input_text: str) -> str."
        )
    return solve


def compute(root: Path, day: int, part: int, test: bool = False) -> str:
    """Run a solution on the selected input and return its string answer."""
    path = solution_path(root, day, part)
    input_path = (path.parent / (TEST_INPUT if test else OFFICIAL_INPUT)).resolve()
    if not input_path.is_file():
        raise SolutionNotFoundError(f"Input file is missing: {input_path}")
    input_text = input_path.read_text(encoding="utf-8")

    previous = Path.cwd()
    os.chdir(path.parent)
    try:
        solve = _solve_callable(_load_solution(path), path)
        answer = solve(input_text)
    finally:
        os.chdir(previous)

    if not isinstance(answer, str):
        raise RuntimeError(
            f"{path.name} solve() must return a string, got {type(answer).__name__}."
        )
    return answer


def run_solution(root: Path, day: int, part: int, test: bool = False) -> int:
    """Run a solution, print its returned answer and elapsed time."""
    started = time.perf_counter()
    answer = compute(root, day, part, test)
    elapsed = time.perf_counter() - started
    print(answer)
    print(f"part {part} finished in {elapsed:.2f}s", flush=True)
    return 0
