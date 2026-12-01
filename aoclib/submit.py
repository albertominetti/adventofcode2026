"""Parse human-readable Advent of Code answer submission responses."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from html.parser import HTMLParser


class Outcome(Enum):
    """Recognized AoC answer submission outcomes."""

    CORRECT = "correct"
    WRONG = "wrong"
    RATE_LIMITED = "rate_limited"
    ALREADY_COMPLETED = "already_completed"
    WRONG_LEVEL = "wrong_level"
    LOGIN_REQUIRED = "login_required"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class SubmissionResult:
    """Parsed submission result and a concise user-facing message."""

    outcome: Outcome
    message: str

    @property
    def exit_code(self) -> int:
        """Return the CLI status required for this result."""
        if self.outcome is Outcome.CORRECT:
            return 0
        if self.outcome is Outcome.RATE_LIMITED:
            return 2
        return 1


class _TextExtractor(HTMLParser):
    """Collect visible text while separating block-level elements."""

    BLOCKS = {"article", "p", "div", "li", "h1", "h2", "h3"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.BLOCKS:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.BLOCKS:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def _plain_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip()


@dataclass(frozen=True)
class DayProgress:
    """Which parts of a day the account has already solved."""

    part1_complete: bool
    part2_complete: bool


def parse_day_progress(html: str) -> DayProgress:
    """Detect solved parts from a personalized day page."""
    text = _plain_text(html).casefold()
    if "both parts of this puzzle are complete" in text:
        return DayProgress(True, True)
    if "the first half of this puzzle is complete" in text:
        return DayProgress(True, False)
    solved_answers = text.count("your puzzle answer was")
    return DayProgress(solved_answers >= 1, solved_answers >= 2)


def resolve_wrong_level(part: int, progress: DayProgress) -> SubmissionResult | None:
    """Clarify an ambiguous 'right level' response using the day page."""
    if part != 2:
        return None
    if progress.part2_complete:
        return SubmissionResult(
            Outcome.ALREADY_COMPLETED,
            "Part 2 is already completed. Nothing was submitted again.",
        )
    if not progress.part1_complete:
        return SubmissionResult(
            Outcome.WRONG_LEVEL,
            "Wrong level: part 1 is not complete yet, so part 2 cannot be submitted.",
        )
    return SubmissionResult(
        Outcome.UNKNOWN,
        "Part 1 is complete but the server rejected part 2; check the puzzle page.",
    )


def parse_submission_response(html: str, part: int) -> SubmissionResult:
    """Classify an AoC response page and produce a readable explanation."""
    text = _plain_text(html)
    lower = text.casefold()

    if any(
        marker in lower
        for marker in (
            "please log in",
            "log in to get your puzzle input",
            "you need to be logged in",
            "you are not logged in",
        )
    ) or "login" in lower:
        return SubmissionResult(
            Outcome.LOGIN_REQUIRED,
            "Login required. Check that your session cookie is valid and has not expired.",
        )
    if "right answer" in lower and "not the right answer" not in lower:
        message = "Correct answer!"
        if part == 1:
            message += " Part 2 is now unlocked."
        return SubmissionResult(Outcome.CORRECT, message)
    if "too recently" in lower or "too many requests" in lower:
        wait_match = re.search(r"(\d+\s*[a-z]+(?:\s+\d+\s*[a-z]+)?)\s+left to wait", lower)
        wait = f" You can try again in {wait_match.group(1)}." if wait_match else ""
        return SubmissionResult(
            Outcome.RATE_LIMITED,
            f"Answer submitted too recently.{wait}",
        )
    if "already completed" in lower or "already complete both parts" in lower:
        return SubmissionResult(
            Outcome.ALREADY_COMPLETED,
            "This level has already been completed.",
        )
    if "right level" in lower or "already complete it" in lower:
        # AoC uses the same stock message for a completed level and a locked
        # level. The submitted level provides the best available distinction.
        if part == 1:
            return SubmissionResult(
                Outcome.ALREADY_COMPLETED,
                "This level appears to be already completed.",
            )
        return SubmissionResult(
            Outcome.WRONG_LEVEL,
            "Wrong level: solve part 1 before submitting part 2, or verify the requested level.",
        )
    if "not the right answer" in lower:
        hint = ""
        if "too high" in lower:
            hint = " The answer is too high."
        elif "too low" in lower:
            hint = " The answer is too low."
        return SubmissionResult(Outcome.WRONG, f"Wrong answer.{hint}")
    return SubmissionResult(
        Outcome.UNKNOWN,
        "Could not recognize the Advent of Code response. Check the website response and your session.",
    )
