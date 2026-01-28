from enum import Enum

import plotly.express as px
import plotly.io as pio

from src.schedule import ScheduleResult

pio.defaults.chromium_args = (
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
)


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
            case ChartFormat.PNG:
                return "image/png"
            case ChartFormat.WEBP:
                return "image/webp"


def plot_schedule(schedule: ScheduleResult, img_format: ChartFormat) -> bytes:
    """Plots a schedule using plotly."""
    dates = []
    modules = []
    durations = []

    # For each coursework 'task', for the day that it exists on, calculate the duration (in minutes) of that task
    # and add that to the bar chart.

    for cw, tasks in schedule.items():
        for start, end in tasks:
            dates.append(start.date())
            duration_mins = (end - start).total_seconds() / 60
            durations.append(duration_mins)
            modules.append(cw)

    fig = px.bar(
        x=dates,
        y=durations,
        color=modules,
        labels={"x": "Date", "y": "Estimated Workload (minutes)", "color": "Module"},
        title="Schedule Overview",
    )

    # one day in milliseconds
    one_day_ms = 24 * 60 * 60 * 1000
    bar_width = 0.8  # width of a bar as a fraction of one day
    # The following makes each bar the width of a day, rather than the default behaviour which scales bar widths
    # randomly
    fig.update_traces(width=one_day_ms * bar_width)

    return fig.to_image(format=img_format.value)
