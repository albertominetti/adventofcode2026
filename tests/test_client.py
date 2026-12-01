from types import SimpleNamespace

import pytest
import requests

from aoclib.client import AoCClientError, fetch_day_page, fetch_input


@pytest.mark.parametrize(
    ("status", "message"),
    [(403, "HTTP 403"), (404, "not be unlocked yet")],
)
def test_fetch_input_non_200_status_is_error(
    monkeypatch: pytest.MonkeyPatch, status: int, message: str
) -> None:
    monkeypatch.setattr(
        requests,
        "request",
        lambda *args, **kwargs: SimpleNamespace(status_code=status, content=b"not an input"),
    )
    with pytest.raises(AoCClientError, match=message):
        fetch_input(2026, 1, "fake-session")


def test_fetch_input_returns_bytes_on_200(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        requests,
        "request",
        lambda *args, **kwargs: SimpleNamespace(status_code=200, content=b"puzzle input\n"),
    )
    assert fetch_input(2026, 1, "fake-session") == b"puzzle input\n"


def test_fetch_day_page_returns_html_on_200(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        requests,
        "request",
        lambda *args, **kwargs: SimpleNamespace(status_code=200, content=b"<article>day</article>"),
    )
    assert fetch_day_page(2026, 1, "fake-session") == "<article>day</article>"


def test_fetch_day_page_non_200_is_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        requests,
        "request",
        lambda *args, **kwargs: SimpleNamespace(status_code=403, content=b"forbidden"),
    )
    with pytest.raises(AoCClientError, match="HTTP 403"):
        fetch_day_page(2026, 1, "fake-session")
