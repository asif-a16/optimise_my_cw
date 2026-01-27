import datetime as dt

from src import models
from src.datetime_helpers import DailyInterval, WeeklyInterval, daily_interval, weekly_interval
from src.schedule import Schedule, edf_schedule


# Tests Schedule class with EDF scheduler and daily_interval
def test_edf_scheduler_1() -> None:
    cw1 = models.Coursework(
        name="Making Your Own Yogurt",
        module="How to Become a Yogurt Male",
        start=dt.datetime(2026, 1, 19, 11),
        end=dt.datetime(2026, 1, 30, 7),
        expected_time=1200,  # 20 hours in minutes
    )

    cw2 = models.Coursework(
        name="DIY Tails",
        module="How to Become a E-Girl",
        start=dt.datetime(2026, 1, 20, 9),
        end=dt.datetime(2026, 1, 23, 19),
        expected_time=720,  # 12 hours in minutes
    )
    working_intervals = daily_interval(
        dt.datetime(2026, 1, 19),
        dt.datetime(2026, 1, 30),
        [
            DailyInterval(start_hour=8, end_hour=13),
            DailyInterval(start_hour=14, end_hour=18),
        ],
    )

    scheduler = Schedule([cw1, cw2], working_intervals, scheduler_type=edf_schedule)

    expected_cw1_intervals = [
        (dt.datetime(2026, 1, 19, 11), dt.datetime(2026, 1, 19, 13)),
        (dt.datetime(2026, 1, 19, 14), dt.datetime(2026, 1, 19, 18)),
        (dt.datetime(2026, 1, 20, 8), dt.datetime(2026, 1, 20, 9)),
        (dt.datetime(2026, 1, 21, 12), dt.datetime(2026, 1, 21, 13)),
        (dt.datetime(2026, 1, 21, 14), dt.datetime(2026, 1, 21, 18)),
        (dt.datetime(2026, 1, 22, 8), dt.datetime(2026, 1, 22, 13)),
        (dt.datetime(2026, 1, 22, 14), dt.datetime(2026, 1, 22, 17)),
    ]

    expected_cw2_intervals = [
        (dt.datetime(2026, 1, 20, 9), dt.datetime(2026, 1, 20, 13)),
        (dt.datetime(2026, 1, 20, 14), dt.datetime(2026, 1, 20, 18)),
        (dt.datetime(2026, 1, 21, 8), dt.datetime(2026, 1, 21, 12)),
    ]

    key1 = f"{cw1.module} - {cw1.name}"
    key2 = f"{cw2.module} - {cw2.name}"

    assert (
        scheduler.get_interval(key1) == expected_cw1_intervals
    ), f"CW1 schedule incorrect: {scheduler.get_interval(key1)}"
    assert (
        scheduler.get_interval(key2) == expected_cw2_intervals
    ), f"CW2 schedule incorrect: {scheduler.get_interval(key2)}"


# Tests Schedule class with EDF scheduler and weekly_interval
def test_edf_scheduler_2() -> None:
    cw1 = models.Coursework(
        name="Make machine learning deep",
        module="Deep Learning",
        start=dt.datetime(2026, 1, 5, 7),
        end=dt.datetime(2026, 1, 30, 19),
        expected_time=8 * 60,  # 8 hours in minutes
    )
    cw2 = models.Coursework(
        name="Generative Models",
        module="Deep Learning",
        start=dt.datetime(2026, 1, 30, 9),
        end=dt.datetime(2026, 2, 27, 19),
        expected_time=16 * 60,  # 16 hours in minutes
    )
    cw3 = models.Coursework(
        name="Checkpoint 1",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(2026, 1, 12, 0),
        end=dt.datetime(2026, 1, 23, 19),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw4 = models.Coursework(
        name="Checkpoint 2",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(2026, 1, 24, 0),
        end=dt.datetime(2026, 2, 6, 19),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw5 = models.Coursework(
        name="Checkpoint 3",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(2026, 2, 7, 0),
        end=dt.datetime(2026, 2, 20, 19),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw6 = models.Coursework(
        name="Checkpoint 4",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(2026, 2, 21, 0),
        end=dt.datetime(2026, 3, 6, 19),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw7 = models.Coursework(
        name="Group Project Report",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(2026, 2, 23, 9),
        end=dt.datetime(2026, 3, 6, 19),
        expected_time=15 * 60,  # 15 hours in minutes
    )
    cw8 = models.Coursework(
        name="Presentation Slides",
        module="Year 3 Software Engineering Group Project",
        start=dt.datetime(2026, 3, 2, 9),
        end=dt.datetime(2026, 3, 13, 19),
        expected_time=20 * 60,  # 20 hours in minutes
    )
    cw9 = models.Coursework(
        name="Learning Definite Programs",
        module="Logic Based Learning",
        start=dt.datetime(2026, 1, 29, 9),
        end=dt.datetime(2026, 2, 9, 19),
        expected_time=10 * 60,  # 10 hours in minutes
    )
    cw10 = models.Coursework(
        name="Assessed Coursework",
        module="Network and Web Security",
        start=dt.datetime(2026, 2, 13, 9),
        end=dt.datetime(2026, 2, 26, 19),
        expected_time=20 * 60,  # 20 hours in minutes
    )

    working_intervals = weekly_interval(
        dt.datetime(2026, 1, 5),
        dt.datetime(2026, 3, 13),
        [
            WeeklyInterval(day_of_week=0, start_hour=11, end_hour=14),
            WeeklyInterval(day_of_week=0, start_hour=17, end_hour=18),
            WeeklyInterval(day_of_week=1, start_hour=12, end_hour=20),
            WeeklyInterval(day_of_week=2, start_hour=13, end_hour=18),
            WeeklyInterval(day_of_week=3, start_hour=14, end_hour=16),
            WeeklyInterval(day_of_week=4, start_hour=16, end_hour=20),
            WeeklyInterval(day_of_week=5, start_hour=12, end_hour=20),
            WeeklyInterval(day_of_week=6, start_hour=14, end_hour=19),
        ],
    )

    scheduler = Schedule(
        [cw1, cw2, cw3, cw4, cw5, cw6, cw7, cw8, cw9, cw10],
        working_intervals,
        scheduler_type=edf_schedule,
    )

    expected_cw1_intervals = [
        (dt.datetime(2026, 1, 5, 11), dt.datetime(2026, 1, 5, 14)),
        (dt.datetime(2026, 1, 5, 17), dt.datetime(2026, 1, 5, 18)),
        (dt.datetime(2026, 1, 6, 12), dt.datetime(2026, 1, 6, 16)),
    ]

    expected_cw2_intervals = [
        (dt.datetime(2026, 1, 31, 16), dt.datetime(2026, 1, 31, 20)),
        (dt.datetime(2026, 2, 1, 14), dt.datetime(2026, 2, 1, 19)),
        (dt.datetime(2026, 2, 2, 11), dt.datetime(2026, 2, 2, 14)),
        (dt.datetime(2026, 2, 2, 17), dt.datetime(2026, 2, 2, 18)),
        (dt.datetime(2026, 2, 3, 12), dt.datetime(2026, 2, 3, 15)),
    ]

    expected_cw3_intervals = [
        (dt.datetime(2026, 1, 12, 11), dt.datetime(2026, 1, 12, 14)),
        (dt.datetime(2026, 1, 12, 17), dt.datetime(2026, 1, 12, 18)),
        (dt.datetime(2026, 1, 13, 12), dt.datetime(2026, 1, 13, 20)),
        (dt.datetime(2026, 1, 14, 13), dt.datetime(2026, 1, 14, 18)),
        (dt.datetime(2026, 1, 15, 14), dt.datetime(2026, 1, 15, 16)),
        (dt.datetime(2026, 1, 16, 16), dt.datetime(2026, 1, 16, 17)),
    ]

    expected_cw4_intervals = [
        (dt.datetime(2026, 1, 24, 12), dt.datetime(2026, 1, 24, 20)),
        (dt.datetime(2026, 1, 25, 14), dt.datetime(2026, 1, 25, 19)),
        (dt.datetime(2026, 1, 26, 11), dt.datetime(2026, 1, 26, 14)),
        (dt.datetime(2026, 1, 26, 17), dt.datetime(2026, 1, 26, 18)),
        (dt.datetime(2026, 1, 27, 12), dt.datetime(2026, 1, 27, 15)),
    ]

    expected_cw5_intervals = [
        (dt.datetime(2026, 2, 7, 12), dt.datetime(2026, 2, 7, 20)),
        (dt.datetime(2026, 2, 8, 14), dt.datetime(2026, 2, 8, 19)),
        (dt.datetime(2026, 2, 9, 11), dt.datetime(2026, 2, 9, 14)),
        (dt.datetime(2026, 2, 9, 17), dt.datetime(2026, 2, 9, 18)),
        (dt.datetime(2026, 2, 10, 12), dt.datetime(2026, 2, 10, 15)),
    ]

    expected_cw6_intervals = [
        (dt.datetime(2026, 2, 21, 12), dt.datetime(2026, 2, 21, 20)),
        (dt.datetime(2026, 2, 22, 14), dt.datetime(2026, 2, 22, 19)),
        (dt.datetime(2026, 2, 23, 11), dt.datetime(2026, 2, 23, 14)),
        (dt.datetime(2026, 2, 23, 17), dt.datetime(2026, 2, 23, 18)),
        (dt.datetime(2026, 2, 24, 12), dt.datetime(2026, 2, 24, 15)),
    ]

    expected_cw7_intervals = [
        (dt.datetime(2026, 2, 24, 15), dt.datetime(2026, 2, 24, 20)),
        (dt.datetime(2026, 2, 25, 13), dt.datetime(2026, 2, 25, 18)),
        (dt.datetime(2026, 2, 26, 14), dt.datetime(2026, 2, 26, 16)),
        (dt.datetime(2026, 2, 27, 16), dt.datetime(2026, 2, 27, 19)),
    ]

    expected_cw8_intervals = [
        (dt.datetime(2026, 3, 2, 11), dt.datetime(2026, 3, 2, 14)),
        (dt.datetime(2026, 3, 2, 17), dt.datetime(2026, 3, 2, 18)),
        (dt.datetime(2026, 3, 3, 12), dt.datetime(2026, 3, 3, 20)),
        (dt.datetime(2026, 3, 4, 13), dt.datetime(2026, 3, 4, 18)),
        (dt.datetime(2026, 3, 5, 14), dt.datetime(2026, 3, 5, 16)),
        (dt.datetime(2026, 3, 6, 16), dt.datetime(2026, 3, 6, 17)),
    ]

    expected_cw9_intervals = [
        (dt.datetime(2026, 1, 29, 14), dt.datetime(2026, 1, 29, 16)),
        (dt.datetime(2026, 1, 30, 16), dt.datetime(2026, 1, 30, 20)),
        (dt.datetime(2026, 1, 31, 12), dt.datetime(2026, 1, 31, 16)),
    ]

    expected_cw10_intervals = [
        (dt.datetime(2026, 2, 13, 16), dt.datetime(2026, 2, 13, 20)),
        (dt.datetime(2026, 2, 14, 12), dt.datetime(2026, 2, 14, 20)),
        (dt.datetime(2026, 2, 15, 14), dt.datetime(2026, 2, 15, 19)),
        (dt.datetime(2026, 2, 16, 11), dt.datetime(2026, 2, 16, 14)),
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
