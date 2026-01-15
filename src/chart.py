import datetime as dt
from dataclasses import dataclass
from enum import Enum, auto

import plotly.express as px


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


def plot_schedule(schedule: Schedule, img_format: ChartFormat) -> bytes:
    """Plots a schedule using plotly."""
    dates = []
    modules = []
    durations = []

    for date, items in schedule:
        for item in items:
            dates.append(date)
            modules.append(item.module)
            durations.append(item.duration)

    fig = px.bar(
        x=dates,
        y=durations,
        color=modules,
        labels={"x": "Date", "y": "Estimated Workload (minutes)", "color": "Module"},
        title="Schedule Overview",
    )

    if img_format == ChartFormat.SVG:
        return fig.to_image(format="svg")
    if img_format == ChartFormat.PNG:
        return fig.to_image(format="png")

    error = f"Unsupported chart format: {img_format}"
    raise ValueError(error)
