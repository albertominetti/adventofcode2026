import os
from pathlib import Path
from collections import Counter

def solve(input_text: str) -> str:
    lines = input_text.splitlines()
    program = lines[0]
    colors = "roygbv"

    longest_program = ""
    c = Counter(program)
    for color in reversed(colors[1:] + "r"):
        longest_program += color * c[color]

    pos = 0
    total = 0

    for c in longest_program:
        d = (colors.index(c) - pos) % 6
        if d == 0:
            d = 6
        total += d
        pos = (pos + d) % 6

    return str(total)


def main() -> str:
    input_path = Path(os.environ.get("AOC_INPUT", "input_test.txt"))
    return solve(input_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    print(main())
