#!/usr/bin/env python3
"""Command-line tools for the Advent of Code 2026 project."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from aoclib.client import AoCClientError, fetch_day_page, post_answer
from aoclib.config import SessionError, resolve_session
from aoclib.days import EASTERN, display_day, event_status, validate_day
from aoclib.download import download_day
from aoclib.runner import (
    SolutionNotFoundError,
    compute,
    parse_solution_path,
    run_solution,
)
from aoclib.submit import (
    Outcome,
    parse_day_progress,
    parse_submission_response,
    resolve_wrong_level,
)

ROOT = Path(__file__).resolve().parent


def _year(value: int | None, now: datetime | None = None) -> int:
    """Resolve an explicit event year or the current US/Eastern year."""
    return value if value is not None else (now or datetime.now(EASTERN)).astimezone(EASTERN).year


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Download inputs, run solutions, and submit answers for AoC 2026."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    day_parser = commands.add_parser("day", help="Show today's event status.")
    day_parser.set_defaults(handler=_day_command)

    download_parser = commands.add_parser("download", help="Download a puzzle input.")
    download_parser.add_argument("--day", type=int, help="Puzzle day (1–12). Defaults to today's unlocked day.")
    download_parser.add_argument("--year", type=int, help="Event year; defaults to the current US/Eastern year.")
    download_parser.add_argument("--force", action="store_true", help="Replace an existing non-empty input.")
    download_parser.set_defaults(handler=_download_command)

    run_parser = commands.add_parser("run", help="Run a solution without submitting it.")
    run_parser.add_argument("day", type=int, nargs="?", help="Puzzle day (1–12).")
    run_parser.add_argument("part", type=int, choices=(1, 2), nargs="?", help="Puzzle part (1 or 2).")
    run_parser.add_argument("--file", type=Path, help="Infer DAY and PART from this solution file.")
    run_parser.add_argument("--test", action="store_true", help="Use input_test.txt.")
    run_parser.set_defaults(handler=_run_command)

    submit_parser = commands.add_parser("submit", help="Submit an answer.")
    submit_parser.add_argument("day", type=int, nargs="?", help="Puzzle day (1–12).")
    submit_parser.add_argument("part", type=int, choices=(1, 2), nargs="?", help="Puzzle part (1 or 2).")
    submit_parser.add_argument(
        "answer",
        nargs="?",
        help="Answer to submit. Omit it and use --run to compute it from input.txt.",
    )
    submit_parser.add_argument(
        "--file",
        type=Path,
        help="Infer DAY and PART from this solution file (e.g. dayNN/mainNNpP.py).",
    )
    submit_parser.add_argument(
        "--run",
        action="store_true",
        help="Run the solution on input.txt and submit the returned string.",
    )
    submit_parser.add_argument("--year", type=int, help="Event year; defaults to the current US/Eastern year.")
    submit_parser.set_defaults(handler=_submit_command)
    return parser


def _day_command(_: argparse.Namespace) -> int:
    status = event_status()
    folder_day = display_day(status)
    input_path = ROOT / f"day{folder_day:02d}" / "input.txt"
    if status.day is not None:
        event_label = f"day {status.day}"
        print(f"Event: {status.year}, {event_label}")
    elif status.next_day is not None:
        print(
            f"Event: {status.year}, not started "
            f"(day 1 unlocks in {status.days_until_next} days)"
        )
    else:
        print(f"Event: {status.year}, completed")
    print(f"Days remaining: {status.days_remaining}")
    print(f"Input: {input_path.relative_to(ROOT)}: {'exists' if input_path.is_file() else 'missing'}")
    return 0


def _download_command(args: argparse.Namespace) -> int:
    now = datetime.now(EASTERN)
    year = _year(args.year, now)
    day = args.day if args.day is not None else event_status(now, EASTERN).day
    if day is None:
        raise ValueError(
            "No puzzle is currently unlocked. Use --day N to request a specific day."
        )
    validate_day(day)
    session = resolve_session(ROOT)
    path, written = download_day(ROOT, year, day, session, args.force)
    if written:
        print(f"Downloaded {path} ({path.stat().st_size} bytes).")
    else:
        print(f"Input already exists; not overwritten: {path}")
    return 0


def _resolve_day_part(args: argparse.Namespace) -> tuple[int, int]:
    """Resolve DAY and PART from explicit arguments or a solution file path."""
    if args.file is not None:
        path = args.file.resolve()
        day, part = parse_solution_path(path)
        expected = (ROOT / f"day{day:02d}" / path.name).resolve()
        if path != expected:
            raise ValueError(f"{path} is not the project solution {expected}.")
        if args.day is not None and args.day != day:
            raise ValueError(
                f"--day {args.day} conflicts with {path.name} (day {day})."
            )
        if args.part is not None and args.part != part:
            raise ValueError(
                f"--part {args.part} conflicts with {path.name} (part {part})."
            )
        return day, part
    if args.day is None or args.part is None:
        raise ValueError("Provide DAY and PART, or use --file to infer them.")
    validate_day(args.day)
    if args.part not in (1, 2):
        raise ValueError("Part must be 1 or 2.")
    return args.day, args.part


def _run_command(args: argparse.Namespace) -> int:
    day, part = _resolve_day_part(args)
    return run_solution(ROOT, day, part, args.test)


def _submit_command(args: argparse.Namespace) -> int:
    day, part = _resolve_day_part(args)
    if args.run:
        if args.answer is not None:
            raise ValueError("Provide either an ANSWER or --run, not both.")
        answer = compute(ROOT, day, part).strip()
        if not answer:
            raise RuntimeError("The solution returned an empty answer.")
        print(f"Computed answer: {answer}")
    elif args.answer is not None:
        answer = args.answer
    else:
        raise ValueError("Provide an ANSWER or use --run to compute it.")
    session = resolve_session(ROOT)
    year = _year(args.year)
    html = post_answer(year, day, part, answer, session)
    result = parse_submission_response(html, part)
    if result.outcome is Outcome.WRONG_LEVEL and part == 2:
        try:
            progress = parse_day_progress(fetch_day_page(year, day, session))
        except AoCClientError:
            progress = None
        if progress is not None:
            refined = resolve_wrong_level(part, progress)
            if refined is not None:
                result = refined
    print(result.message)
    return result.exit_code


def main(argv: list[str] | None = None) -> int:
    """Parse command-line arguments and run the selected command."""
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except (AoCClientError, SessionError, SolutionNotFoundError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
