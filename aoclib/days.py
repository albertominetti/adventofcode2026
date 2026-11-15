"""Advent of Code calendar and timezone helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def _zone(name: str, winter_offset: int) -> tzinfo:
    """Load an IANA zone or use its fixed winter offset for the event season."""
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        # AoC unlocks only in November/December, when both zones use standard
        # time. This fallback also keeps the CLI usable on minimal containers.
        return timezone(timedelta(hours=winter_offset), name)


EASTERN = _zone("America/New_York", -5)
SWISS = _zone("Europe/Zurich", 1)
EVENT_DAYS = 12


@dataclass(frozen=True)
class EventStatus:
    """The event calendar state at a particular moment."""

    year: int
    day: int | None
    days_remaining: int
    next_day: int | None
    days_until_next: int | None


def event_status(
    now: datetime | None = None,
    timezone: tzinfo = EASTERN,
) -> EventStatus:
    """Return the event state, interpreting ``now`` in the supplied timezone."""
    current = now or datetime.now(timezone)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone)
    local = current.astimezone(timezone)
    year = local.year

    if local.month == 12 and 1 <= local.day <= EVENT_DAYS:
        return EventStatus(year, local.day, EVENT_DAYS - local.day, None, None)

    if (local.month, local.day) < (12, 1):
        next_release = date(year, 12, 1)
        return EventStatus(
            year,
            None,
            EVENT_DAYS,
            1,
            (next_release - local.date()).days,
        )

    return EventStatus(year, None, 0, None, None)


def resolve_event_day(
    now: datetime | None = None,
    timezone: tzinfo = EASTERN,
) -> int | None:
    """Return the unlocked calendar day, or ``None`` outside Dec 1–12."""
    return event_status(now, timezone).day


def validate_day(day: int) -> int:
    """Validate and return an Advent of Code 2026 day number."""
    if not 1 <= day <= EVENT_DAYS:
        raise ValueError(f"Day must be between 1 and {EVENT_DAYS}.")
    return day


def display_day(status: EventStatus) -> int:
    """Choose a useful day folder to display when the event is not active."""
    if status.day is not None:
        return status.day
    return 1 if status.next_day == 1 else EVENT_DAYS


def timezone_by_name(name: str) -> tzinfo:
    """Return an IANA timezone, raising a clear error for unknown names."""
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        fallbacks = {
            "America/New_York": EASTERN,
            "US/Eastern": EASTERN,
            "Europe/Zurich": SWISS,
        }
        if name in fallbacks:
            return fallbacks[name]
        raise ValueError(f"Unknown timezone: {name}") from exc
