import datetime as dt

import pytest

from src.data.models import scheduler as models
from src.services.scheduling.schedule import NoValidScheduleError, procrastination_schedule


def _minutes_by_day(intervals: list[tuple[dt.datetime, dt.datetime]]) -> dict[dt.date, int]:
    totals: dict[dt.date, int] = {}
    for start, end in intervals:
        totals[start.date()] = totals.get(start.date(), 0) + int((end - start).total_seconds() // 60)
    return totals


def test_procrastination_schedule_uses_latest_intervals() -> None:
    """Verify that work is scheduled as late as possible."""
    cw = models.Coursework(
        name="Procrastinate",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=10, hour=0, tzinfo=dt.UTC),
        expected_time=180,  # 3 hours
    )

    working_intervals = [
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
            dt.datetime(year=2026, month=1, day=9, hour=17, tzinfo=dt.UTC),
        ),
    ]

    schedule = procrastination_schedule([cw], working_intervals)

    # Should use the latest available interval first
    expected_intervals = [
        (
            dt.datetime(year=2026, month=1, day=7, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=7, hour=15, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=9, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=9, hour=17, tzinfo=dt.UTC),
        ),
    ]

    key = f"{cw.module} - {cw.name}"
    assert schedule[key] == expected_intervals


def test_procrastination_schedule_respects_release_dates() -> None:
    """Verify that work is not scheduled before release date."""
    cw = models.Coursework(
        name="Late Release",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=7, hour=12, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=10, hour=0, tzinfo=dt.UTC),
        expected_time=120,  # 2 hours
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=9, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=9, hour=17, tzinfo=dt.UTC),
        ),
    ]

    schedule = procrastination_schedule([cw], working_intervals)

    # Should only use the second interval (after release date)
    expected_intervals = [
        (
            dt.datetime(year=2026, month=1, day=9, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=9, hour=17, tzinfo=dt.UTC),
        ),
    ]

    key = f"{cw.module} - {cw.name}"
    assert schedule[key] == expected_intervals


def test_procrastination_schedule_raises_when_impossible() -> None:
    """Verify that error is raised when scheduling is impossible."""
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
            dt.datetime(year=2026, month=1, day=7, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=7, hour=15, tzinfo=dt.UTC),
        ),
    ]

    with pytest.raises(NoValidScheduleError, match="Cannot schedule coursework"):
        procrastination_schedule([cw], working_intervals)


def test_procrastination_schedule_multiple_courseworks_latest_deadline_first() -> None:
    """Verify that coursework with later deadline is scheduled first (procrastinated more)."""
    cw1 = models.Coursework(
        name="Earlier Due",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        expected_time=60,
    )
    cw2 = models.Coursework(
        name="Later Due",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=12, tzinfo=dt.UTC),
        expected_time=60,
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

    schedule = procrastination_schedule([cw1, cw2], working_intervals)

    key1 = f"{cw1.module} - {cw1.name}"
    key2 = f"{cw2.module} - {cw2.name}"
    expected_cw1 = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=10, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
        ),
    ]
    expected_cw2 = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        ),
    ]

    assert schedule[key1] == expected_cw1
    assert schedule[key2] == expected_cw2


def test_procrastination_schedule_tie_uses_earlier_release_date() -> None:
    """When deadlines tie, prioritize coursework with earlier release date."""
    cw1 = models.Coursework(
        name="Earlier Release",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=12, tzinfo=dt.UTC),
        expected_time=60,
    )
    cw2 = models.Coursework(
        name="Later Release",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=12, tzinfo=dt.UTC),
        expected_time=60,
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        ),
    ]

    schedule = procrastination_schedule([cw1, cw2], working_intervals)

    key1 = f"{cw1.module} - {cw1.name}"
    key2 = f"{cw2.module} - {cw2.name}"

    # Earlier release (cw1) should be scheduled first within the late time slot
    expected_cw1 = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        ),
    ]
    expected_cw2 = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=10, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
        ),
    ]

    assert schedule[key1] == expected_cw1
    assert schedule[key2] == expected_cw2


def test_procrastination_schedule_tie_uses_module_name() -> None:
    """When deadlines and release dates tie, use module name as final tiebreaker."""
    cw1 = models.Coursework(
        name="Task A",
        module="AAA Module",
        start=dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=12, tzinfo=dt.UTC),
        expected_time=60,
    )
    cw2 = models.Coursework(
        name="Task B",
        module="ZZZ Module",
        start=dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=7, hour=12, tzinfo=dt.UTC),
        expected_time=60,
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        ),
    ]

    schedule = procrastination_schedule([cw1, cw2], working_intervals)

    key1 = f"{cw1.module} - {cw1.name}"
    key2 = f"{cw2.module} - {cw2.name}"

    # AAA Module should be scheduled first (alphabetically before ZZZ)
    expected_cw1 = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
        ),
    ]
    expected_cw2 = [
        (
            dt.datetime(year=2026, month=1, day=6, hour=10, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=11, tzinfo=dt.UTC),
        ),
    ]

    assert schedule[key1] == expected_cw1
    assert schedule[key2] == expected_cw2


def test_procrastination_schedule_uses_latest_when_unsorted() -> None:
    """Verify that latest intervals are used even when working_intervals is unsorted."""
    cw = models.Coursework(
        name="Ordering",
        module="Scheduler 101",
        start=dt.datetime(year=2026, month=1, day=5, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=6, hour=0, tzinfo=dt.UTC),
        expected_time=60,
    )

    working_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=10, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=5, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=16, tzinfo=dt.UTC),
        ),
    ]

    schedule = procrastination_schedule([cw], working_intervals)

    expected_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=16, tzinfo=dt.UTC),
        ),
    ]

    key = f"{cw.module} - {cw.name}"
    assert schedule[key] == expected_intervals
