"""VS Code debugger entry point for today's unlocked puzzle."""

from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

from .days import event_status
from .runner import solution_path


def main() -> None:
    """Execute a selected part in-process so the debugger attaches to the solution."""
    if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2"):
        raise SystemExit("Usage: python -m aoclib.debug_today <part>")
    part = int(sys.argv[1])
    root = Path(__file__).resolve().parent.parent
    status = event_status()
    day = status.day
    if day is None:
        raise SystemExit("No Advent of Code puzzle is currently unlocked.")
    target = solution_path(root, day, part)
    os.environ.setdefault("AOC_INPUT", "input.txt")
    os.chdir(target.parent)
    runpy.run_path(target.name, run_name="__main__")


if __name__ == "__main__":
    main()
