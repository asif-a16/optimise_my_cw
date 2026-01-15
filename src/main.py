import datetime as dt

from fastapi import FastAPI, Response
from pydantic import BaseModel

from chart import ChartFormat, ScheduleItem, plot_schedule

app = FastAPI()

class ScheduleRequest(BaseModel):
    """Docstring for ScheduleRequest."""
    coursework_name: str
    estimated_hours: int
    deadline: str

@app.get(
    "/chart",

    # set the media type
    responses = {200: {"content": {"image/png": {}}}},

    # stop FastAPI from trying to convert the response to JSON
    response_class=Response,
)
def get_chart() -> Response:
    """Generates a png schedule."""
    test_data = [
    (
        dt.date(2026, 1, 1),
        [ScheduleItem(module="SEGP", duration=60), ScheduleItem(module="Natural Language Processing", duration=60)],
    ),
    (dt.date(2026, 1, 3), [ScheduleItem(module="SEGP", duration=150)]),
    (
        dt.date(2026, 1, 4),
        [
            ScheduleItem(module="Deep Learning", duration=30),
            ScheduleItem(module="SEGP", duration=120),
            ScheduleItem(module="Network and Web Security", duration=90),
        ],
    ),
]
    img_bytes: bytes = plot_schedule(test_data, ChartFormat.PNG)

    return Response(content=img_bytes, media_type="image/png")
