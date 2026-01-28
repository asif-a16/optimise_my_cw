from fastapi import FastAPI, HTTPException, Response

from src.chart import ChartFormat, plot_schedule
from src.models import ScheduleRequest
from src.schedule import ScheduleResult, compute_schedule

app = FastAPI()


@app.get("/status")
def get_status() -> dict:
    """Get the status of the service."""
    return {
        "status": "good",
    }


@app.post("/schedule")
def create_schedule(request: ScheduleRequest) -> ScheduleResult:
    """Create an optimized schedule based on coursework and working intervals."""
    try:
        schedule: ScheduleResult = compute_schedule(request).get_schedule()
    except ValueError as err:
        # ValueError means the scheduler cannot find a valid schedule
        raise HTTPException(
            status_code=400,
            detail=str(err),
        ) from err
    else:
        return schedule


@app.post("/schedule/{img_format}", response_class=Response)
def create_schedule_graph(request: ScheduleRequest, img_format: ChartFormat = ChartFormat.PNG) -> Response:
    """Returns a schedule chart based on the provided coursework and working intervals."""
    try:
        schedule = compute_schedule(request).get_schedule()
    except ValueError as err:
        # ValueError means the scheduler cannot find a valid schedule
        raise HTTPException(
            status_code=400,
            detail=str(err),
        ) from err
    return Response(content=plot_schedule(schedule, img_format), media_type=img_format.media_type())
