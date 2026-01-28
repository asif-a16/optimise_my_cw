import datetime as dt

from src.chart import ChartFormat, plot_schedule
from src.datetime_helpers import DailyInterval
from src.models import Coursework
from src.schedule import edf_schedule

# Test Data:
cw1 = Coursework(
    name="Making Your Own Yogurt",
    module="How to Become a Yogurt Male",
    start=dt.datetime(year=2026, month=1, day=19, hour=11, tzinfo=dt.UTC),
    end=dt.datetime(year=2026, month=1, day=30, hour=7, tzinfo=dt.UTC),
    expected_time=1200,  # 20 hours in minutes
)

cw2 = Coursework(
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

test_cw = Coursework(
    name="Intro to Machine Learning",
    module="CW1",
    start=dt.datetime(year=2026, month=1, day=19, hour=9, tzinfo=dt.UTC),
    end=dt.datetime(year=2026, month=1, day=25, hour=23, minute=59, tzinfo=dt.UTC),
    expected_time=120,
)


def test_plot_schedule() -> None:
    """Test that a schedule can be generated visually for each format type."""
    schedule = edf_schedule([cw1, cw2], working_intervals)
    for chart_format in ChartFormat:
        plot_schedule(schedule, chart_format)
