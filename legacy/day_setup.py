"""Backward-compatible wrapper for the 2024 day_setup.py script."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from aoc import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main(["download"]))
