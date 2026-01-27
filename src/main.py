from fastapi import FastAPI, HTTPException, Response

from src.chart import ChartFormat, plot_schedule
from src.datetime_helpers import weekly_interval
from src.models import ScheduleRequest
from src.schedule import edf_schedule, schedule_t

app = FastAPI()

def compute_schedule(request: ScheduleRequest) -> schedule_t:
    """Run the scheduler algorithm to produce an optimised schedule for the given courseworks."""
    # find the timeframe the courseworks are between by finding the min. and max. datetimes
    first_dt = min(cw.start for cw in request.courseworks)
    last_dt = max(cw.end for cw in request.courseworks)

    # convert to date rather than datetime
    first = (first_dt.year, first_dt.month, first_dt.day)
    last = (last_dt.year, last_dt.month, last_dt.day)

    working_intervals = weekly_interval(
        first,
        last,
        request.config.weekly_availability,
    )

    return edf_schedule(request.courseworks, working_intervals)

@app.get("/status")
def get_status() -> dict:
    """Get the status of the service."""
    return {
        "status": "good",
    }

@app.post("/schedule")
def create_schedule(request: ScheduleRequest) -> dict:  # noqa: D103
    try:
        schedule = compute_schedule(request)
        return {
                "strategy": "EDF",
                "schedule": [
                    {
                        "coursework": cw.name,
                        "module": cw.module,
                        "intervals": intervals,
                    }
                    for cw, intervals in schedule
                ],
            }

    except ValueError as err:
        # ValueError means the scheduler cannot find a valid schedule
        raise HTTPException(
            status_code=400,
            detail=str(err),
        ) from err

@app.post("/schedule/{img_format}", response_class=Response)
def create_schedule_graph(request: ScheduleRequest, img_format: ChartFormat = ChartFormat.PNG) -> Response:
    """Returns a schedule chart based on the provided coursework and working intervals."""
    schedule = compute_schedule(request)
    return Response(content=plot_schedule(schedule, img_format), media_type=img_format.media_type())
