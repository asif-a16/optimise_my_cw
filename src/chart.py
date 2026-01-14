import datetime as dt
from dataclasses import dataclass
from enum import Enum, auto

import plotly.express


# At the moment this class is a placeholder because the exact format of
# a schedule has not been written yet.
@dataclass
class ScheduleItem:
    """Represents one task that can be scheduled."""

    module: str
    duration: int  # duration in minutes


Schedule = list[tuple[dt.date, list[ScheduleItem]]]


class ChartFormat(Enum):
    """The format in which a chart is generated."""

    SVG = auto()
    PNG = auto()


def plot_schedule(schedule: Schedule, format: ChartFormat):
    """Plots a schedule using plotly."""
    dates = []
    modules = []
    durations = []

    for date, items in schedule:
        for item in items:
            dates.append(date)
            modules.append(item.module)
            durations.append(item.duration)

    fig = plotly.express.bar(
        x=dates,
        y=durations,
        color=modules,
        labels={"x": "Date", "y": "Estimated Workload (minutes)", "color": "Module"},
        title="Schedule Overview",
    )
    if format == ChartFormat.SVG:
        fig.write_image("chart.svg")
    elif format == ChartFormat.PNG:
        fig.write_image("chart.png")
