import pytest

from aoclib.submit import (
    DayProgress,
    Outcome,
    parse_day_progress,
    parse_submission_response,
    resolve_wrong_level,
)


@pytest.mark.parametrize(
    ("html", "part", "outcome", "phrase"),
    [
        ("<article>That's the right answer!</article>", 1, Outcome.CORRECT, "Part 2 is now unlocked"),
        ("<article>That's not the right answer; your answer is too high.</article>", 1, Outcome.WRONG, "too high"),
        ("<article>That's not the right answer; your answer is too low.</article>", 2, Outcome.WRONG, "too low"),
        ("<article>You gave an answer too recently; you have 1m 2s left to wait.</article>", 1, Outcome.RATE_LIMITED, "1m 2s"),
        ("<article>This level was already completed.</article>", 1, Outcome.ALREADY_COMPLETED, "already"),
        ("<article>You don't seem to be solving the right level.</article>", 2, Outcome.WRONG_LEVEL, "part 1"),
        ("<article>Please log in to get your puzzle input.</article>", 1, Outcome.LOGIN_REQUIRED, "session"),
    ],
)
def test_submission_response_outcomes(
    html: str, part: int, outcome: Outcome, phrase: str
) -> None:
    result = parse_submission_response(html, part)
    assert result.outcome is outcome
    assert phrase.casefold() in result.message.casefold()


def test_submission_exit_codes() -> None:
    assert parse_submission_response("<article>That's the right answer!</article>", 2).exit_code == 0
    assert parse_submission_response("<article>wrong</article>", 1).exit_code == 1
    assert parse_submission_response("<article>too recently</article>", 1).exit_code == 2


def test_day_progress_detects_both_completed_parts() -> None:
    html = (
        "<article><p>Your puzzle answer was <code>1</code>.</p>"
        "<p>Your puzzle answer was <code>2</code>.</p>"
        "<p>Both parts of this puzzle are complete!</p></article>"
    )
    assert parse_day_progress(html) == DayProgress(True, True)


def test_day_progress_detects_first_half_only() -> None:
    html = (
        "<article><p>Your puzzle answer was <code>1</code>.</p>"
        "<p>The first half of this puzzle is complete!</p></article>"
    )
    assert parse_day_progress(html) == DayProgress(True, False)


def test_day_progress_is_empty_for_unsolved_day() -> None:
    assert parse_day_progress("<article>Day 1</article>") == DayProgress(False, False)


def test_ambiguous_part2_response_checks_completion() -> None:
    assert (
        resolve_wrong_level(2, DayProgress(True, True)).outcome
        is Outcome.ALREADY_COMPLETED
    )
    assert (
        resolve_wrong_level(2, DayProgress(False, False)).outcome
        is Outcome.WRONG_LEVEL
    )
    assert (
        resolve_wrong_level(2, DayProgress(True, False)).outcome
        is Outcome.UNKNOWN
    )
    assert resolve_wrong_level(1, DayProgress(True, True)) is None
