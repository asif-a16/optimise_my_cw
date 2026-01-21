import datetime as dt

from src.chart import ChartFormat, Schedule, plot_schedule
from src.models import Coursework

test_data: Schedule = [
    Coursework(
        "Intro to Machine Learning", "CW1", dt.datetime(2026, 1, 19, 9), dt.datetime(2026, 1, 25, 23, 59), 120,
    ), (dt.datetime(2026, 1, 19, 9), dt.datetime(2026, 1, 19, 11))
]


def test_plot_schedule() -> None:
    plot_schedule(test_data, ChartFormat.SVG)
