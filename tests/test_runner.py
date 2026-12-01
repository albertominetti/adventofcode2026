from pathlib import Path

import pytest

from aoclib.runner import compute, parse_solution_path

SOLUTION = """\
def solve(input_text: str) -> str:
    return str(sum(int(line) for line in input_text.splitlines()))
"""


def _make_day(root: Path, solution: str = SOLUTION) -> Path:
    folder = root / "day01"
    folder.mkdir()
    (folder / "main01p1.py").write_text(solution, encoding="utf-8")
    (folder / "input.txt").write_text("1\n2\n", encoding="utf-8")
    (folder / "input_test.txt").write_text("10\n20\n", encoding="utf-8")
    return folder


def test_compute_uses_official_input_by_default(tmp_path: Path) -> None:
    _make_day(tmp_path)
    assert compute(tmp_path, 1, 1) == "3"


def test_compute_uses_test_input_when_asked(tmp_path: Path) -> None:
    _make_day(tmp_path)
    assert compute(tmp_path, 1, 1, test=True) == "30"


def test_compute_requires_a_string_result(tmp_path: Path) -> None:
    _make_day(tmp_path, "def solve(input_text: str) -> int:\n    return len(input_text)\n")
    with pytest.raises(RuntimeError, match="must return a string"):
        compute(tmp_path, 1, 1)


def test_compute_requires_a_solve_function(tmp_path: Path) -> None:
    _make_day(tmp_path, "def main() -> str:\n    return '0'\n")
    with pytest.raises(RuntimeError, match="must define solve"):
        compute(tmp_path, 1, 1)


def test_parse_solution_path_reads_day_and_part() -> None:
    assert parse_solution_path(Path("day01/main01p2.py")) == (1, 2)
    assert parse_solution_path(Path("/tmp/day12/main12p1.py")) == (12, 1)


@pytest.mark.parametrize(
    "path",
    [
        Path("day01/input.txt"),
        Path("day01/main1p1.py"),
        Path("day01/main01p3.py"),
        Path("solutions/main01p1.py"),
    ],
)
def test_parse_solution_path_rejects_unexpected_names(path: Path) -> None:
    with pytest.raises(ValueError):
        parse_solution_path(path)
