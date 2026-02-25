from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles

from src.data.models.cw_warnings import (
    DeadlineConflictRequest,
    DeadlineConflictResult,
    OverlapConflictRequest,
    OverlapConflictResult,
)
from src.data.models.scheduler import ScheduleRequest, SchedulingStrategy
from src.services.cw_warnings.deadline import find_deadline_issues
from src.services.cw_warnings.overlap import find_overlap_issues
from src.services.scheduling.schedule import (
    ScheduleResult,
    SchedulerFn,
    compute_schedule,
    edf_schedule,
    minmaxxed_schedule,
    procrastination_schedule,
)

app = FastAPI()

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

@app.post("/warnings/overlaps", tags=["warnings"])
def get_overlaps(request: OverlapConflictRequest) -> OverlapConflictResult:
    """Analyse a list of coursework and find issues with clashing deadlines."""
    try:
        issues = find_overlap_issues(request)
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(err)) from err
    else:
        return issues


@app.get("/status", tags=["debug"])
def get_status() -> dict:
    """Check the health status of the service."""
    return {"status": "good"}


app.mount("/", StaticFiles(directory="public", html=True), name="public")
