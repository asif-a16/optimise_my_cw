import datetime as dt

from src.chart import ChartFormat, plot_schedule
from src.datetime_helpers import DailyInterval, daily_interval
from src.models import Coursework
from src.schedule import edf_schedule

# Test Data:
cw1 = Coursework(
        name="Making Your Own Yogurt",
        module="How to Become a Yogurt Male",
        start=dt.datetime(2026, 1, 19, 11),
        end=dt.datetime(2026, 1, 30, 7),
        expected_time=1200,  # 20 hours in minutes
    )

cw2 = Coursework(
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

test_cw = Coursework(
    name="Intro to Machine Learning",
    module="CW1",
    start=dt.datetime(2026, 1, 19, 9),
    end=dt.datetime(2026, 1, 25, 23, 59),
    expected_time=120,
)

def test_plot_schedule() -> None:
    """Test that a schedule can be generated visually for each format type."""
    schedule = edf_schedule([cw1, cw2], working_intervals)
    for chart_format in ChartFormat:
        plot_schedule(schedule, chart_format)
