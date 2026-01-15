import datetime as dt
from dataclasses import dataclass
from enum import Enum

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

    SVG = "svg"
    PNG = "png"
    WEBP = "webp"

    def media_type(self) -> str:
        """Returns the media type for this format."""
        match self:
            case ChartFormat.SVG:
                return "image/svg+xml"
            case ChartFormat.SVG:
                return "image/svg+xml"
            case ChartFormat.PNG:
                return "image/png"
            case ChartFormat.WEBP:
                return "image/webp"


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

    return fig.to_image(format=img_format.value)
