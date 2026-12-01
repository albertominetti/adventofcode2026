import os
from collections import Counter
from math import prod
from pathlib import Path


def solve(input_text: str) -> str:
    counts = Counter(input_text.splitlines())
    bottom3 = sorted(counts.items(), key=lambda item: item[1])[:3]
    return str(prod(int(value) for value, _ in bottom3))


def main() -> str:
    input_path = Path(os.environ.get("AOC_INPUT", "input_test.txt"))
    return solve(input_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    print(main())
