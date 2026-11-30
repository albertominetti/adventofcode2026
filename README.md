# Advent of Code 2026 (Python)

A small Python toolkit and solution workspace for Alberto's Advent of Code 2026. It keeps the familiar `dayNN/` folders and `mainNNp1.py` / `mainNNp2.py` solution names, with safe input downloads, timed runs, and explicit answer submission.

Advent of Code 2026 has 12 puzzles, released December 1–12. New puzzles unlock at midnight US/Eastern time (06:00 in Europe/Zurich during December). The tools determine the current release day using US/Eastern time. Advent of Code leaderboards are private; this project does not create or configure one.

## Requirements

- Python 3.14
- [`uv`](https://docs.astral.sh/uv/)
- A browser account at [adventofcode.com](https://adventofcode.com) for downloading inputs and submitting answers
- VS Code is optional

## Session cookie

The download and submit commands require the private `session` cookie from a logged-in Advent of Code browser session:

1. Sign in at Advent of Code.
2. Open your browser's developer tools and inspect the site's cookies for `session`.
3. Copy its value into a local `.env` file as `AOC_SESSION=...`, or set the `AOC_SESSION` environment variable.

Keep this value secret. The lookup order is:

1. `AOC_SESSION` environment variable
2. `AOC_SESSION` in `.env`
3. Legacy `cookies.txt`, matching `session=([a-f0-9]+)`

The session value is never printed by the tools. `.env` and `cookies.txt` are ignored by Git. Start from `.env.example` with `cp .env.example .env`, then edit `.env` locally. Do not commit credentials.

## Setup with a local virtual environment

From the repository root:

```sh
uv sync
cp .env.example .env
. .venv/bin/activate
```

`uv sync` creates `.venv`, installs the runtime dependencies from `pyproject.toml`, and includes the `dev` dependency group by default. `uv.lock` pins the resolved versions. Add your real session value to `.env`. If your platform uses a different virtualenv executable path, adjust the VS Code interpreter setting accordingly.

## Setup with the devcontainer

Open this folder in VS Code and choose **Reopen in Container**. The container uses `mcr.microsoft.com/devcontainers/python:2-3.14-bookworm`; its post-create step installs `uv` and runs `uv sync` to create `.venv` and install the project and development dependencies. Create `.env` locally inside the workspace and provide the session value there; it is ignored by Git and must never be committed. The devcontainer does not create or copy credentials.

## Commands

Run commands from the project root:

```sh
uv run python aoc.py day
uv run python aoc.py download
uv run python aoc.py download --day 3
uv run python aoc.py download --day 3 --year 2025
uv run python aoc.py download --day 3 --force
uv run python aoc.py run 3 1
uv run python aoc.py run 3 2 --test
uv run python aoc.py submit 3 1 12345
```

- `day` reports the current US/Eastern event year/day, remaining event days, and whether the corresponding `dayNN/input.txt` exists. Before December it reports the countdown to day 1; outside the active event it shows the nearest relevant day folder.
- `download` downloads the currently unlocked day's personal input. Use `--day` for a specific day; `--year` defaults to the current US/Eastern year. It creates the day folder, an empty `input_test.txt`, and only missing solution stubs. A non-empty input is preserved unless `--force` is specified.
- `run DAY PART` runs `dayNN/mainNNpN.py` with the day folder as its working directory. `--test` sets `AOC_INPUT=input_test.txt`; otherwise it is `input.txt`. Output is streamed and elapsed wall-clock time is printed. Running a solution never submits an answer.
- `submit DAY PART ANSWER` explicitly submits exactly the provided answer. It reports the response category and exits with status 0 for correct, 1 for wrong/API error, or 2 when rate-limited.

The 2024-compatible wrapper remains available:

```sh
uv run python legacy/day_setup.py
```

It downloads today's unlocked input and creates missing test/solution starter files through the same downloader.

Solution starters read the selected input with:

```python
input_path = Path(os.environ.get("AOC_INPUT", "input.txt"))
```

## VS Code

The `.vscode/` configuration recommends the Python and debugpy extensions, enables pytest discovery, and provides these tasks:

- **AoC: download today** (also the default build task)
- **AoC: download specific day**
- **AoC: run current file**
- **AoC: run day/part**
- **AoC: run day/part on test input**
- **AoC: submit answer**

Use the Run and Debug panel for **Debug current solution file** or **Debug today part 1/part 2**. Debugging today requires that the event day is currently unlocked and its solution file exists.

Suggested shortcuts are in `.vscode/keybindings.suggested.json`:

- `Ctrl+Alt+D`: download today
- `Ctrl+Alt+1`: run part 1 (prompts for day)
- `Ctrl+Alt+2`: run part 2 (prompts for day)
- `Ctrl+Alt+S`: submit an answer

VS Code does not load keybindings directly from `.vscode/`, and `tasks.json` cannot define custom keyboard shortcuts. The default build task, **AoC: download today**, can be run with **Ctrl+Shift+B**. Run the other project tasks from **Terminal: Run Task**.

The suggested `Ctrl+Alt` shortcuts are in `.vscode/keybindings.suggested.json`. To use them, copy those entries into your user `keybindings.json` or a dedicated profile's `keybindings.json`; they apply whenever that user keybindings file or profile is active, not only in this workspace. If your VS Code does not offer workspace/profile association, switch to the dedicated profile manually when working on this project. Project-only custom shortcuts otherwise require a VS Code extension that activates for this workspace.

## Project layout

```text
aoc.py                  CLI entry point
aoclib/                 Calendar, HTTP, configuration, runner, and templates
dayNN/                  Created on demand; personal input is ignored by Git
legacy/day_setup.py     Backward-compatible setup wrapper
tests/                  Network-free pytest suite
pyproject.toml          Project and dependency configuration
uv.lock                 Resolved dependency versions
.vscode/                Tasks, debugger, settings, extensions, shortcuts
.devcontainer/          Python 3.14 development container
```

No future `dayNN/` folders are pre-created. `input_test.txt` and solution files may be committed; personal `input.txt` files are ignored.

## Tests

Install development dependencies and run the network-free suite:

```sh
uv run python -m pytest -q
```

HTTP responses are mocked in tests. Tests cover timezone/day resolution, session precedence, download success and HTTP failures, overwrite protection, and answer response parsing.

## Puzzle content and privacy

Advent of Code puzzle text and personal puzzle inputs are copyrighted/private and must not be published. Do not commit puzzle statements, downloaded `input.txt` files, session cookies, or `.env`. The repository intentionally contains no puzzle text or personal inputs. Follow the [Advent of Code usage and copyright guidance](https://adventofcode.com/about).
