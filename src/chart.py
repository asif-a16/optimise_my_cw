from enum import Enum

import plotly.express as px
import plotly.io as pio

from src import schedule

Schedule = list[schedule.Coursework]

pio.kaleido.scope.chromium_args = (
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


def plot_schedule(schedule: Schedule, img_format: ChartFormat) -> bytes:
    """Plots a schedule using plotly."""
    dates = []
    modules = []
    durations = []

    for cw in schedule:
        dates.append(cw.release_date.date())
        modules.append(cw.course_name)
        durations.append(cw.duration)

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
    fig.update_traces(width=one_day_ms * bar_width)

    return fig.to_image(format=img_format.value)
