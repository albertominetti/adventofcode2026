from datetime import datetime, timezone
from aoclib.days import EASTERN, SWISS, event_status, resolve_event_day


def test_event_day_uses_eastern_timezone_on_utc_boundary() -> None:
    just_before_eastern_midnight = datetime(2026, 12, 2, 4, 59, tzinfo=timezone.utc)
    assert resolve_event_day(just_before_eastern_midnight) == 1
    assert resolve_event_day(datetime(2026, 12, 2, 5, 0, tzinfo=timezone.utc)) == 2


def test_fixed_timestamp_can_be_interpreted_in_other_timezones() -> None:
    moment = datetime(2026, 11, 30, 23, 30, tzinfo=timezone.utc)
    assert resolve_event_day(moment, EASTERN) is None
    assert resolve_event_day(moment, SWISS) == 1
    assert event_status(moment, timezone.utc).next_day == 1


def test_days_remaining_and_before_event_countdown() -> None:
    active = event_status(datetime(2026, 12, 5, 12, tzinfo=EASTERN))
    before = event_status(datetime(2026, 11, 15, 12, tzinfo=EASTERN))
    assert (active.day, active.days_remaining) == (5, 7)
    assert before.day is None
    assert before.days_until_next == 16
