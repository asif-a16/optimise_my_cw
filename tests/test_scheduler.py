import datetime as dt

from datetime_helpers import daily_interval, weekly_interval
from schedule import Coursework, edf_schedule


# Tests edf_schedule and daily_interval
def test_edf_scheduler_1() -> None:
    cw1 = Coursework(
        course_name = "How to Become a Yogurt Male",
        course_id = 1,
        coursework_name = "Making Your Own Yogurt",
        release_date = dt.datetime(2026, 1, 19, 11),
        due_date = dt.datetime(2026, 1, 30, 7),
        duration = 20,
    )

    cw2 = Coursework(
        course_name = "How to Become a E-Girl",
        course_id = 2,
        coursework_name = "DIY Tails",
        release_date = dt.datetime(2026, 1, 20, 9),
        due_date = dt.datetime(2026, 1, 23, 19),
        duration = 12,
    )

    working_intervals = daily_interval(2026, 1, 19,
                                       2026, 1, 21,
                                       [(8,13), (14, 18)])

    edf_schedule([cw1, cw2], working_intervals)

    expected_cw1_intervals = [
        (dt.datetime(2026, 1, 19, 11), dt.datetime(2026, 1, 19, 13)),
        (dt.datetime(2026, 1, 19, 14), dt.datetime(2026, 1, 19, 18)),
        (dt.datetime(2026, 1, 20, 8), dt.datetime(2026, 1, 20, 9)),
        (dt.datetime(2026, 1, 21, 12), dt.datetime(2026, 1, 21, 13)),
        (dt.datetime(2026, 1, 21, 14), dt.datetime(2026, 1, 21, 18)),
    ]

    expected_cw2_intervals = [
        (dt.datetime(2026, 1, 20, 9), dt.datetime(2026, 1, 20, 13)),
        (dt.datetime(2026, 1, 20, 14), dt.datetime(2026, 1, 20, 18)),
        (dt.datetime(2026, 1, 21, 8), dt.datetime(2026, 1, 21, 12)),
    ]

    assert cw1.work_intervals == expected_cw1_intervals, f"CW1 schedule incorrect: {cw1.work_intervals}"
    assert cw2.work_intervals == expected_cw2_intervals, f"CW2 schedule incorrect: {cw2.work_intervals}"
    print("EDF test 1 passed")

# Tests edf_schedule and weekly_interval
def test_edf_scheduler_2() -> None:
    cw1 = Coursework(
        course_name = "Deep Learning",
        course_id = 60034,
        coursework_name = "Make machine learning deep",
        release_date = dt.datetime(2026, 1, 5, 7),
        due_date = dt.datetime(2026, 1, 30, 19),
        duration = 8,
    )
    cw2 = Coursework(
        course_name = "Deep Learning",
        course_id = 60034,
        coursework_name = "Generative Models",
        release_date = dt.datetime(2026, 1, 30, 9),
        due_date = dt.datetime(2026, 2, 27, 19),
        duration = 16,
    )
    cw3 = Coursework(
        course_name = "Year 3 Software Engineering Group Project",
        course_id = 60021,
        coursework_name = "Checkpoint 1",
        release_date = dt.datetime(2026, 1, 12, 0),
        due_date = dt.datetime(2026, 1, 23, 19),
        duration = 20,
    )
    cw4 = Coursework(
        course_name = "Year 3 Software Engineering Group Project",
        course_id = 60021,
        coursework_name = "Checkpoint 2",
        release_date = dt.datetime(2026, 1, 24, 0),
        due_date = dt.datetime(2026, 2, 6, 19),
        duration = 20,
    )
    cw5 = Coursework(
        course_name = "Year 3 Software Engineering Group Project",
        course_id = 60021,
        coursework_name = "Checkpoint 3",
        release_date = dt.datetime(2026, 2, 7, 0),
        due_date = dt.datetime(2026, 2, 20, 19),
        duration = 20,
    )
    cw6 = Coursework(
        course_name = "Year 3 Software Engineering Group Project",
        course_id = 60021,
        coursework_name = "Checkpoint 4",
        release_date = dt.datetime(2026, 2, 21, 0),
        due_date = dt.datetime(2026, 3, 6, 19),
        duration = 20,
    )
    cw7 = Coursework(
        course_name = "Year 3 Software Engineering Group Project",
        course_id = 60021,
        coursework_name = "Group Project Report",
        release_date = dt.datetime(2026, 2, 23, 9),
        due_date = dt.datetime(2026, 3, 6, 19),
        duration = 15,
    )
    cw8 = Coursework(
        course_name = "Year 3 Software Engineering Group Project",
        course_id = 60021,
        coursework_name = "Presentation Slides",
        release_date = dt.datetime(2026, 3, 2, 9),
        due_date = dt.datetime(2026, 3, 13, 19),
        duration = 20,
    )
    cw9 = Coursework(
        course_name = "Logic Based Learning",
        course_id = 60013,
        coursework_name = "Learning Definite Programs",
        release_date = dt.datetime(2026, 1, 29, 9),
        due_date = dt.datetime(2026, 2, 9, 19),
        duration = 10,
    )
    cw10 = Coursework(
        course_name = "Network and Web Security",
        course_id = 60015,
        coursework_name = "Assessed Coursework",
        release_date = dt.datetime(2026, 2, 13, 9),
        due_date = dt.datetime(2026, 2, 26, 19),
        duration = 20,
    )

    working_intervals = weekly_interval(2026, 1, 5, 2026, 3, 13,
                                        [(0, 11, 14), (0, 17, 18), (1, 12, 20), (2, 13, 18),
                                         (3, 14, 16), (4, 16, 20), (5, 12, 20), (6, 14, 19)])
    edf_schedule([cw1, cw2, cw3, cw4, cw5, cw6, cw7, cw8, cw9, cw10], working_intervals)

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

    assert cw1.work_intervals == expected_cw1_intervals, f"CW1 schedule incorrect: {cw1.work_intervals}"
    assert cw2.work_intervals == expected_cw2_intervals, f"CW2 schedule incorrect: {cw2.work_intervals}"
    assert cw3.work_intervals == expected_cw3_intervals, f"CW3 schedule incorrect: {cw3.work_intervals}"
    assert cw4.work_intervals == expected_cw4_intervals, f"CW4 schedule incorrect: {cw4.work_intervals}"
    assert cw5.work_intervals == expected_cw5_intervals, f"CW5 schedule incorrect: {cw5.work_intervals}"
    assert cw6.work_intervals == expected_cw6_intervals, f"CW6 schedule incorrect: {cw6.work_intervals}"
    assert cw7.work_intervals == expected_cw7_intervals, f"CW7 schedule incorrect: {cw7.work_intervals}"
    assert cw8.work_intervals == expected_cw8_intervals, f"CW8 schedule incorrect: {cw8.work_intervals}"
    assert cw9.work_intervals == expected_cw9_intervals, f"CW9 schedule incorrect: {cw9.work_intervals}"
    assert cw10.work_intervals == expected_cw10_intervals, f"CW10 schedule incorrect: {cw10.work_intervals}"
    print("EDF test 2 passed")
