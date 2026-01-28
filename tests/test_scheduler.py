import datetime as dt

from src import models
from src.datetime_helpers import DailyInterval, DayOfWeek, WeeklyInterval
from src.schedule import Schedule, edf_schedule


# Tests Schedule class with EDF scheduler and daily_interval
def test_edf_scheduler_1() -> None:
    cw1 = models.Coursework(
        name="Making Your Own Yogurt",
        module="How to Become a Yogurt Male",
        start=dt.datetime(year=2026, month=1, day=19, hour=11, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=30, hour=7, tzinfo=dt.UTC),
        expected_time=1200,  # 20 hours in minutes
    )

    cw2 = models.Coursework(
        name="DIY Tails",
        module="How to Become a E-Girl",
        start=dt.datetime(year=2026, month=1, day=20, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=23, hour=19, tzinfo=dt.UTC),
        expected_time=720,  # 12 hours in minutes
    )
    working_intervals = DailyInterval.create(
        dt.datetime(year=2026, month=1, day=19, tzinfo=dt.UTC),
        dt.datetime(year=2026, month=1, day=30, tzinfo=dt.UTC),
        [
            DailyInterval(start_hour=8, end_hour=13),
            DailyInterval(start_hour=14, end_hour=18),
        ],
    )

    scheduler = Schedule([cw1, cw2], working_intervals, scheduler_type=edf_schedule)

    expected_cw1_intervals = [
        (
            dt.datetime(year=2026, month=1, day=19, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=19, hour=13, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=19, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=19, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=20, hour=8, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=20, hour=9, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=21, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=21, hour=13, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=21, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=21, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=22, hour=8, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=22, hour=13, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=22, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=22, hour=17, tzinfo=dt.UTC),
        ),
    ]

    expected_cw2_intervals = [
        (
            dt.datetime(year=2026, month=1, day=20, hour=9, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=20, hour=13, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=20, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=20, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=21, hour=8, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=21, hour=12, tzinfo=dt.UTC),
        ),
    ]

    key1 = f"{cw1.module} - {cw1.name}"
    key2 = f"{cw2.module} - {cw2.name}"

    assert scheduler.get_interval(key1) == expected_cw1_intervals, (
        f"CW1 schedule incorrect: {scheduler.get_interval(key1)}"
    )
    assert scheduler.get_interval(key2) == expected_cw2_intervals, (
        f"CW2 schedule incorrect: {scheduler.get_interval(key2)}"
    )


# Tests Schedule class with EDF scheduler and weekly_interval
def test_edf_scheduler_2() -> None:
    cw1 = models.Coursework(
        name="Make machine learning deep",
        module="Deep Learning",
        start=dt.datetime(year=2026, month=1, day=5, hour=7, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=30, hour=19, tzinfo=dt.UTC),
        expected_time=8 * 60,  # 8 hours in minutes
    )
    cw2 = models.Coursework(
        name="Generative Models",
        module="Deep Learning",
        start=dt.datetime(year=2026, month=1, day=30, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=2, day=27, hour=19, tzinfo=dt.UTC),
        expected_time=16 * 60,  # 16 hours in minutes
    )
    cw3 = models.Coursework(
        name="Checkpoint 1",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(year=2026, month=1, day=12, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=1, day=23, hour=19, tzinfo=dt.UTC),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw4 = models.Coursework(
        name="Checkpoint 2",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(year=2026, month=1, day=24, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=2, day=6, hour=19, tzinfo=dt.UTC),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw5 = models.Coursework(
        name="Checkpoint 3",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(year=2026, month=2, day=7, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=2, day=20, hour=19, tzinfo=dt.UTC),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw6 = models.Coursework(
        name="Checkpoint 4",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(year=2026, month=2, day=21, hour=0, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=3, day=6, hour=19, tzinfo=dt.UTC),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw7 = models.Coursework(
        name="Group Project Report",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(year=2026, month=2, day=23, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=3, day=6, hour=19, tzinfo=dt.UTC),
        expected_time=15 * 60,  # 15 hours in minutes
    )
    cw8 = models.Coursework(
        name="Presentation Slides",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(year=2026, month=3, day=2, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=3, day=13, hour=19, tzinfo=dt.UTC),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw9 = models.Coursework(
        name="Learning Definite Programs",
        module="Logic Based Learning",
        start=dt.datetime(year=2026, month=1, day=29, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=2, day=9, hour=19, tzinfo=dt.UTC),
        expected_time=10 * 60,  # 10 hours in minutes
    )
    cw10 = models.Coursework(
        name="Assessed Coursework",
        module="Network and Web Security",
        start=dt.datetime(year=2026, month=2, day=13, hour=9, tzinfo=dt.UTC),
        end=dt.datetime(year=2026, month=2, day=26, hour=19, tzinfo=dt.UTC),
        expected_time=20 * 60,  # 20 hours in minutes
    )

    working_intervals = WeeklyInterval.create(
        dt.datetime(year=2026, month=1, day=5, tzinfo=dt.UTC),
        dt.datetime(year=2026, month=3, day=13, tzinfo=dt.UTC),
        [
            WeeklyInterval(DayOfWeek.MONDAY, start_hour=11, end_hour=14),
            WeeklyInterval(DayOfWeek.MONDAY, start_hour=17, end_hour=18),
            WeeklyInterval(DayOfWeek.TUESDAY, start_hour=12, end_hour=20),
            WeeklyInterval(DayOfWeek.WEDNESDAY, start_hour=13, end_hour=18),
            WeeklyInterval(DayOfWeek.THURSDAY, start_hour=14, end_hour=16),
            WeeklyInterval(DayOfWeek.FRIDAY, start_hour=16, end_hour=20),
            WeeklyInterval(DayOfWeek.SATURDAY, start_hour=12, end_hour=20),
            WeeklyInterval(DayOfWeek.SUNDAY, start_hour=14, end_hour=19),
        ],
    )

    scheduler = Schedule(
        [cw1, cw2, cw3, cw4, cw5, cw6, cw7, cw8, cw9, cw10],
        working_intervals,
        scheduler_type=edf_schedule,
    )

    expected_cw1_intervals = [
        (
            dt.datetime(year=2026, month=1, day=5, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=5, hour=17, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=5, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=6, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=6, hour=16, tzinfo=dt.UTC),
        ),
    ]

    expected_cw2_intervals = [
        (
            dt.datetime(year=2026, month=1, day=31, hour=16, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=31, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=1, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=1, hour=19, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=2, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=2, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=2, hour=17, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=2, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=3, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=3, hour=15, tzinfo=dt.UTC),
        ),
    ]

    expected_cw3_intervals = [
        (
            dt.datetime(year=2026, month=1, day=12, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=12, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=12, hour=17, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=12, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=13, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=13, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=14, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=14, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=15, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=15, hour=16, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=16, hour=16, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=16, hour=17, tzinfo=dt.UTC),
        ),
    ]

    expected_cw4_intervals = [
        (
            dt.datetime(year=2026, month=1, day=24, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=24, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=25, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=25, hour=19, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=26, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=26, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=26, hour=17, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=26, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=27, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=27, hour=15, tzinfo=dt.UTC),
        ),
    ]

    expected_cw5_intervals = [
        (
            dt.datetime(year=2026, month=2, day=7, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=7, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=8, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=8, hour=19, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=9, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=9, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=9, hour=17, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=9, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=10, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=10, hour=15, tzinfo=dt.UTC),
        ),
    ]

    expected_cw6_intervals = [
        (
            dt.datetime(year=2026, month=2, day=21, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=21, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=22, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=22, hour=19, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=23, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=23, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=23, hour=17, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=23, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=24, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=24, hour=15, tzinfo=dt.UTC),
        ),
    ]

    expected_cw7_intervals = [
        (
            dt.datetime(year=2026, month=2, day=24, hour=15, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=24, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=25, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=25, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=26, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=26, hour=16, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=27, hour=16, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=27, hour=19, tzinfo=dt.UTC),
        ),
    ]

    expected_cw8_intervals = [
        (
            dt.datetime(year=2026, month=3, day=2, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=3, day=2, hour=14, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=3, day=2, hour=17, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=3, day=2, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=3, day=3, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=3, day=3, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=3, day=4, hour=13, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=3, day=4, hour=18, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=3, day=5, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=3, day=5, hour=16, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=3, day=6, hour=16, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=3, day=6, hour=17, tzinfo=dt.UTC),
        ),
    ]

    expected_cw9_intervals = [
        (
            dt.datetime(year=2026, month=1, day=29, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=29, hour=16, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=30, hour=16, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=30, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=1, day=31, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=1, day=31, hour=16, tzinfo=dt.UTC),
        ),
    ]

    expected_cw10_intervals = [
        (
            dt.datetime(year=2026, month=2, day=13, hour=16, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=13, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=14, hour=12, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=14, hour=20, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=15, hour=14, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=15, hour=19, tzinfo=dt.UTC),
        ),
        (
            dt.datetime(year=2026, month=2, day=16, hour=11, tzinfo=dt.UTC),
            dt.datetime(year=2026, month=2, day=16, hour=14, tzinfo=dt.UTC),
        ),
    ]

    assert scheduler.get_interval(f"{cw1.module} - {cw1.name}") == expected_cw1_intervals
    assert scheduler.get_interval(f"{cw2.module} - {cw2.name}") == expected_cw2_intervals
    assert scheduler.get_interval(f"{cw3.module} - {cw3.name}") == expected_cw3_intervals
    assert scheduler.get_interval(f"{cw4.module} - {cw4.name}") == expected_cw4_intervals
    assert scheduler.get_interval(f"{cw5.module} - {cw5.name}") == expected_cw5_intervals
    assert scheduler.get_interval(f"{cw6.module} - {cw6.name}") == expected_cw6_intervals
    assert scheduler.get_interval(f"{cw7.module} - {cw7.name}") == expected_cw7_intervals
    assert scheduler.get_interval(f"{cw8.module} - {cw8.name}") == expected_cw8_intervals
    assert scheduler.get_interval(f"{cw9.module} - {cw9.name}") == expected_cw9_intervals
    assert scheduler.get_interval(f"{cw10.module} - {cw10.name}") == expected_cw10_intervals
