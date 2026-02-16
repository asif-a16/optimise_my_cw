import datetime as dt

import pytest

from src.data.models import scheduler as models
from src.services.scheduling.schedule import NoValidScheduleError, edf_schedule, minmaxxed_schedule
from src.util.datetime_helpers import capped_working_intervals


def _minutes_by_day(intervals: list[tuple[dt.datetime, dt.datetime]]) -> dict[dt.date, int]:
    totals: dict[dt.date, int] = {}
    for start, end in intervals:
        totals[start.date()] = totals.get(start.date(), 0) + int((end - start).total_seconds() // 60)
    return totals


def test_minmaxxed_schedule_finds_min_daily_limit() -> None:
    cw = models.Coursework(
        name="Min Daily Limit",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=10, hour=0, tzinfo=dt.UTC),
        expected_time=300,  # 5 hours
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=5, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=7, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=7, hour=15, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=7, hour=16, minute=30, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=7, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=9, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=9, hour=16, tzinfo=dt.UTC),
        ),
    ]

    schedule = minmaxxed_schedule([cw], working_intervals)

    expected_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=7, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=7, hour=15, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=9, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=9, hour=16, tzinfo=dt.UTC),
        ),
    ]

    key = f"{cw.module} - {cw.name}"
    assert schedule[key] == expected_intervals

    daily_totals = _minutes_by_day(schedule[key])
    assert max(daily_totals.values()) == 120

    capped = capped_working_intervals(working_intervals, daily_limit_minutes=105)
    with pytest.raises(NoValidScheduleError, match="Cannot schedule coursework"):
        edf_schedule([cw], capped)


def test_minmaxxed_schedule_raises_when_impossible() -> None:
    cw = models.Coursework(
        name="Impossible",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=10, hour=0, tzinfo=dt.UTC),
        expected_time=500,  # 8h20m
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=5, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=7, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=7, hour=15, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=7, hour=16, minute=30, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=7, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=9, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=9, hour=16, tzinfo=dt.UTC),
        ),
    ]

    with pytest.raises(NoValidScheduleError, match="No feasible schedule"):
        minmaxxed_schedule([cw], working_intervals)


def test_minmaxxed_schedule_quantizes_to_15_min_steps() -> None:
    cw = models.Coursework(
        name="Quantized",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=0, tzinfo=dt.UTC),
        expected_time=150,  # 2h30m
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=12, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        ),
    ]

    schedule = minmaxxed_schedule([cw], working_intervals)

    expected_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=10, minute=15, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=10, minute=15, tzinfo=dt.UTC),
        ),
    ]

    key = f"{cw.module} - {cw.name}"
    assert schedule[key] == expected_intervals

    daily_totals = _minutes_by_day(schedule[key])
    assert max(daily_totals.values()) == 75


def test_minmaxxed_schedule_reaches_max_daily_limit() -> None:
    cw = models.Coursework(
        name="Max Daily",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=0, tzinfo=dt.UTC),
        expected_time=240,  # 4 hours
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
        ),
    ]

    schedule = minmaxxed_schedule([cw], working_intervals)

    expected_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
        ),
    ]

    key = f"{cw.module} - {cw.name}"
    assert schedule[key] == expected_intervals

    daily_totals = _minutes_by_day(schedule[key])
    assert max(daily_totals.values()) == 120


def test_minmaxxed_schedule_uses_earliest_intervals_when_unsorted() -> None:
    cw = models.Coursework(
        name="Ordering",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=6, hour=0, tzinfo=dt.UTC),
        expected_time=60,
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=16, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=10, tzinfo=dt.UTC),
        ),
    ]

    schedule = minmaxxed_schedule([cw], working_intervals)

    expected_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=10, tzinfo=dt.UTC),
        ),
    ]

    key = f"{cw.module} - {cw.name}"
    assert schedule[key] == expected_intervals


def test_minmaxxed_schedule_multiple_courseworks_edf_tiebreak() -> None:
    cw1 = models.Coursework(
        name="Earlier Due",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        expected_time=90,
    )
    cw2 = models.Coursework(
        name="Later Due",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=12, tzinfo=dt.UTC),
        expected_time=150,
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=12, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        ),
    ]

    schedule = minmaxxed_schedule([cw1, cw2], working_intervals)

    key1 = f"{cw1.module} - {cw1.name}"
    key2 = f"{cw2.module} - {cw2.name}"

    expected_cw1 = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=10, minute=30, tzinfo=dt.UTC),
        ),
    ]
    expected_cw2 = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=10, minute=30, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
        ),
    ]

    assert schedule[key1] == expected_cw1
    assert schedule[key2] == expected_cw2
