import datetime as dt

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

from chart import ChartFormat, ScheduleItem, plot_schedule
from models import ScheduleRequest

app = FastAPI()

@app.get(
    "/chart/{img_format}",

    # stop FastAPI from trying to convert the response to JSON
    response_class=Response,
)
def get_chart(img_format: ChartFormat) -> Response:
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

    return Response(content = plot_schedule(test_data, img_format), media_type=img_format.media_type())

@app.post("/schedule", status_code=200)
def create_schedule(request: ScheduleRequest):
    print(f"Received request: {request}"
          f" with {len(request.courseworks)} courseworks.")
    return { 
        "message": "Data validation passed, scheduling in process..",
        "data_summary": {
            "task_count": len(request.courseworks),
            "config": request.config.model_dump()
        }
    }