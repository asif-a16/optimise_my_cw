import datetime as dt

from src.chart import ChartFormat, Schedule, plot_schedule
from src.models import Coursework

test_cw = Coursework(
    name = "Intro to Machine Learning",
    module ="CW1",
    start = dt.datetime(2026, 1, 19, 9),
    end = dt.datetime(2026, 1, 25, 23, 59),
    expected_time = 120)
test_data: Schedule = {test_cw: []}
test_interval = (dt.datetime(2026, 1, 19, 9), dt.datetime(2026, 1, 19, 11))
test_data[test_cw].append(test_interval)



def test_plot_schedule() -> None:
    plot_schedule(test_data, ChartFormat.SVG)
