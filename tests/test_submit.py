import pytest

from aoclib.submit import Outcome, parse_submission_response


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
