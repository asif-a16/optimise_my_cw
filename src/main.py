from fastapi import FastAPI, Response, status

from src.chart import ChartFormat, plot_schedule
from src.datetime_helpers import daily_interval
from src.models import ScheduleRequest
from src.schedule import edf_schedule_api

app = FastAPI()

@app.get("/status")
def get_status() -> dict:
    """Get the status of the service."""
    return {
        "status": "good",
    }

@app.post("/schedule", status_code=status.HTTP_501_NOT_IMPLEMENTED)
def create_schedule(request: ScheduleRequest) -> dict:
    """Returns a schedule given the input tasks."""
    # For Thames: Have this properly pass through the scheduler
    # Also once that is done replace the status code and the status code in the tests
    return {
        "message": "This endpoint is a WIP",
        "data_summary": {
            "task_count": len(request.courseworks),
            "config": request.config.model_dump(),
        },
    }


@app.post("/schedule/{img_format}", response_class=Response)
def create_schedule_graph(request: ScheduleRequest, img_format: ChartFormat = ChartFormat.PNG) -> Response:
    """Returns a schedule chart based on the provided coursework and working intervals."""
    # hardcoded in for now
    working_intervals = daily_interval((2026, 1, 19), (2026, 1, 21), [(8, 13), (14, 18)])
    schedule = edf_schedule_api(request.courseworks, working_intervals)
    return Response(content=plot_schedule(schedule, img_format), media_type=img_format.media_type())
