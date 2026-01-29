from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles

from src.chart import ChartFormat, plot_schedule
from src.models import ScheduleRequest
from src.repository import ModuleRepository
from src.schedule import ScheduleResult, compute_schedule

app = FastAPI()

repo = ModuleRepository()
repo.populate_dummy_data()

# get all available modules
@app.get("/modules")
def get_available_modules() -> dict:
    """Return all available modules."""
    return {"modules": repo.get_all_modules()}

# for calendar visualization

@app.post("/schedule/calendar")
def get_calendar_events(request: ScheduleRequest) -> dict:
    """Receives a schedule request (courseworks + config), computes the optimal schedule.

    Returns events formatted for the frontend calendar.

    This is a stateless endpoint: Input(Raw Data) -> Output(Calendar Events).
    """
    try:
        schedule_instance = compute_schedule(request)
        events = schedule_instance.to_calendar_events()
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    else:
        return {"events": events}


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

# static files
app.mount("/", StaticFiles(directory="public", html=True), name="public")
