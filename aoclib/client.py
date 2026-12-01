"""HTTP client functions for Advent of Code."""

from __future__ import annotations

from dataclasses import dataclass

import requests

USER_AGENT = (
    "AdventOfCode2026Python/1.0 "
    "(personal puzzle helper; https://adventofcode.com)"
)
BASE_URL = "https://adventofcode.com"


class AoCClientError(RuntimeError):
    """Raised for HTTP errors or non-successful AoC responses."""


@dataclass(frozen=True)
class HttpResult:
    """A small, transport-independent HTTP response value."""

    status_code: int
    body: bytes


def _request(
    method: str,
    url: str,
    session: str,
    *,
    data: dict[str, str] | None = None,
    timeout: float = 30,
) -> HttpResult:
    """Make an AoC request without exposing the session cookie in diagnostics."""
    try:
        response = requests.request(
            method,
            url,
            headers={
                "Cookie": f"session={session}",
                "User-Agent": USER_AGENT,
            },
            data=data,
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise AoCClientError(f"Could not reach Advent of Code: {exc}") from exc
    return HttpResult(response.status_code, response.content)


def fetch_input(year: int, day: int, session: str) -> bytes:
    """Fetch an input and reject all non-200 responses with actionable errors."""
    result = _request(
        "GET", f"{BASE_URL}/{year}/day/{day}/input", session
    )
    if result.status_code != 200:
        if result.status_code == 400:
            hint = " Check that you are logged in and your session has not expired."
        elif result.status_code == 404:
            hint = " This puzzle may not be unlocked yet; check the event date."
        elif result.status_code in (401, 403):
            hint = " Check that your session cookie is valid and logged in."
        else:
            hint = ""
        raise AoCClientError(
            f"Input download failed with HTTP {result.status_code}.{hint}"
        )
    return result.body


def fetch_day_page(year: int, day: int, session: str) -> str:
    """Fetch the personalized day page used to check completed parts."""
    result = _request("GET", f"{BASE_URL}/{year}/day/{day}", session)
    if result.status_code != 200:
        if result.status_code in (401, 403):
            hint = " Check that your session cookie is valid and logged in."
        elif result.status_code == 404:
            hint = " This puzzle may not be unlocked yet; check the event date."
        else:
            hint = ""
        raise AoCClientError(
            f"Day page fetch failed with HTTP {result.status_code}.{hint}"
        )
    return result.body.decode("utf-8", errors="replace")


def post_answer(year: int, day: int, part: int, answer: str, session: str) -> str:
    """Submit one answer and return the response HTML."""
    result = _request(
        "POST",
        f"{BASE_URL}/{year}/day/{day}/answer",
        session,
        data={"level": str(part), "answer": answer},
    )
    if result.status_code == 429:
        return result.body.decode("utf-8", errors="replace")
    if result.status_code != 200:
        if result.status_code in (401, 403, 400):
            hint = " Check that you are logged in and your session has not expired."
        else:
            hint = ""
        raise AoCClientError(
            f"Answer submission failed with HTTP {result.status_code}.{hint}"
        )
    return result.body.decode("utf-8", errors="replace")
