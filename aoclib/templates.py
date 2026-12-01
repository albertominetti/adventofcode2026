"""Templates and filesystem helpers for creating a day folder."""

from __future__ import annotations

from pathlib import Path

from .days import validate_day


def solution_template(day: int, part: int) -> str:
    """Return a minimal input-aware solution starter."""
    validate_day(day)
    if part not in (1, 2):
        raise ValueError("Part must be 1 or 2.")
    return (
        "import os\n"
        "from pathlib import Path\n"
        "\n"
        "\n"
        "def solve(input_text: str) -> str:\n"
        "    lines = input_text.splitlines()\n"
        "    # TODO: Solve Advent of Code 2026, day "
        f"{day}, part {part}.\n"
        "    return str(len(lines))\n"
        "\n"
        "\n"
        "def main() -> str:\n"
        '    input_path = Path(os.environ.get("AOC_INPUT", "input_test.txt"))\n'
        '    return solve(input_path.read_text(encoding="utf-8"))\n'
        "\n"
        "\n"
        'if __name__ == "__main__":\n'
        "    print(main())\n"
    )


def ensure_day_files(root: Path, day: int) -> list[Path]:
    """Create a day directory and missing starter files without overwriting."""
    validate_day(day)
    folder = root / f"day{day:02d}"
    folder.mkdir(parents=True, exist_ok=True)
    paths = [folder / "input_test.txt"]
    paths.extend(folder / f"main{day:02d}p{part}.py" for part in (1, 2))
    for path in paths:
        if path.exists():
            continue
        if path.name == "input_test.txt":
            path.touch()
        else:
            part = int(path.stem[-1])
            path.write_text(solution_template(day, part), encoding="utf-8")
    return paths
