import os
from pathlib import Path
from collections import Counter
from math import prod

def main() -> None:
    input_path = Path(os.environ.get("AOC_INPUT", "input.txt"))
    lines = input_path.read_text(encoding="utf-8").splitlines()
    c = Counter(lines)
    top3 = sorted(c.items(), key=lambda x: x[1], reverse=True)[:3]
    print(prod(int(x[0]) for x in top3))


if __name__ == "__main__":
    main()
