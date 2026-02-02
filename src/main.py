from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles

from src.chart import ChartFormat, plot_schedule
from src.models import ScheduleRequest, SchedulingStrategy
from src.repository import ModuleRepository
from src.schedule import (
    ScheduleResult,
    SchedulerFn,
    compute_schedule,
    edf_schedule,
    minmaxxed_schedule,
)

app = FastAPI()

repo = ModuleRepository()
repo.populate_dummy_data()

SCHEDULERS = {
    SchedulingStrategy.EDF: edf_schedule,
    SchedulingStrategy.MINMAX: minmaxxed_schedule,
}

def _get_scheduler(strategy: SchedulingStrategy) -> SchedulerFn:
    """Safely retrieves the scheduler function.

    Falls back to 'edf_schedule' to prevent passing None to the compute function.
    """
    return SCHEDULERS.get(strategy, edf_schedule)


@app.get("/modules")
def get_available_modules() -> dict:
    """Retrieve the list of all available modules."""
    return {"modules": repo.get_all_modules()}


@app.post("/schedule/calendar")
def get_calendar_events(request: ScheduleRequest) -> dict:
    """Compute the schedule and return events formatted for a calendar view."""
    try:
        # Use helper to ensure a valid function is always passed
        scheduler_fn = _get_scheduler(request.config.strategy)

        schedule_instance = compute_schedule(request, scheduler_fn=scheduler_fn)
        events = schedule_instance.to_calendar_events()
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    else:
        return {"events": events}





@app.post("/schedule")
def create_schedule(request: ScheduleRequest) -> ScheduleResult:
    """Generate a raw schedule based on the provided coursework and configuration."""
    try:
        scheduler_fn = _get_scheduler(request.config.strategy)
        schedule = compute_schedule(request, scheduler_fn=scheduler_fn).get_schedule()
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    else:
        return schedule


@app.post("/schedule/{img_format}", response_class=Response)
def create_schedule_graph(
    request: ScheduleRequest, img_format: ChartFormat = ChartFormat.PNG,
) -> Response:
    """Generate a visual graph of the schedule in the specified image format."""
    try:
        scheduler_fn = _get_scheduler(request.config.strategy)
        schedule = compute_schedule(request, scheduler_fn=scheduler_fn).get_schedule()
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err

    return Response(
        content=plot_schedule(schedule, img_format), media_type=img_format.media_type(),
    )


@app.get("/status")
def get_status() -> dict:
    """Check the health status of the service."""
    return {"status": "good"}


app.mount("/", StaticFiles(directory="public", html=True), name="public")
