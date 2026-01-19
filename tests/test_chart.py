import datetime as dt

from src.chart import ChartFormat, Schedule, plot_schedule
from src.schedule import Coursework

test_data: Schedule = [
    Coursework(
        "Intro to Machine Learning", 1, "CW1", dt.datetime(2026, 1, 19, 9), dt.datetime(2026, 1, 25, 23, 59), 120,
    ),
]


def test_plot_schedule() -> None:
    plot_schedule(test_data, ChartFormat.SVG)
