from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles

from src.data.models.cw_warnings import DeadlineConflictRequest, DeadlineConflictResult
from src.data.models.scheduler import ScheduleRequest, SchedulingStrategy
from src.data.repository import ModuleRepository
from src.services.cw_warnings.deadline import find_deadline_issues
from src.services.scheduling.schedule import (
    ScheduleResult,
    SchedulerFn,
    compute_schedule,
    edf_schedule,
    minmaxxed_schedule,
    procrastination_schedule,
)

app = FastAPI()

repo = ModuleRepository()
repo.populate_dummy_data()

SCHEDULERS = {
    SchedulingStrategy.EDF: edf_schedule,
    SchedulingStrategy.MINMAX: minmaxxed_schedule,
    SchedulingStrategy.LATE: procrastination_schedule,
}


def _get_scheduler(strategy: SchedulingStrategy) -> SchedulerFn:
    """Safely retrieves the scheduler function.

    Falls back to 'edf_schedule' to prevent passing None to the compute function.
    """
    return SCHEDULERS.get(strategy, edf_schedule)


@app.get("/modules", tags=["debug"])
def get_available_modules() -> dict:
    """Retrieve the list of all available modules."""
    return {"modules": repo.get_all_modules()}


@app.post("/schedule/calendar", tags=["scheduling"])
def get_calendar_events(request: ScheduleRequest) -> dict:
    """Compute the schedule and return events formatted for a calendar view."""
    try:
        # Use helper to ensure a valid function is always passed
        scheduler_fn = _get_scheduler(request.config.strategy)

        schedule_instance = compute_schedule(request, scheduler_fn=scheduler_fn)
        events = schedule_instance.to_calendar_events()
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(err)) from err
    else:
        return {"events": events}


@app.post("/schedule", tags=["scheduling"])
def create_schedule(request: ScheduleRequest) -> ScheduleResult:
    """Generate a raw schedule based on the provided coursework and configuration."""
    try:
        scheduler_fn = _get_scheduler(request.config.strategy)
        schedule = compute_schedule(request, scheduler_fn=scheduler_fn).get_schedule()
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(err)) from err
    else:
        return schedule


@app.post("/warnings/deadlines", tags=["warnings"])
def get_deadline_warnings(request: DeadlineConflictRequest) -> DeadlineConflictResult:
    """Analyse a list of coursework and find issues with clashing deadlines."""
    try:
        issues = find_deadline_issues(request)
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(err)) from err
    else:
        return issues


@app.get("/status", tags=["debug"])
def get_status() -> dict:
    """Check the health status of the service."""
    return {"status": "good"}


app.mount("/", StaticFiles(directory="public", html=True), name="public")
