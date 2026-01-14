import sys

sys.path.append("./src")
import datetime as dt

from chart import ChartFormat, ScheduleItem, plot_schedule

test_data = [
    (
        dt.date(2026, 1, 1),
        [ScheduleItem(module="SEGP", duration=60), ScheduleItem(module="Natural Language Processing", duration=60)],
    ),
    (dt.date(2026, 1, 3), [ScheduleItem(module="SEGP", duration=150)]),
    (
        dt.date(2026, 1, 4),
        [
            ScheduleItem(module="Deep Learning", duration=30),
            ScheduleItem(module="SEGP", duration=120),
            ScheduleItem(module="Network and Web Security", duration=90),
        ],
    ),
]


def test_plot_schedule():
    plot_schedule(test_data, ChartFormat.SVG)


test_plot_schedule()
