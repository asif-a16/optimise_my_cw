from fastapi import FastAPI, HTTPException, Response

from src.chart import ChartFormat, plot_schedule
from src.datetime_helpers import daily_interval, weekly_interval
from src.models import ScheduleRequest
from src.schedule import Schedule

app = FastAPI()


@app.get("/status")
def get_status() -> dict:
    """Get the status of the service."""
    return {
        "status": "good",
    }


@app.post("/schedule")
def create_schedule(request: ScheduleRequest) -> dict:  # noqa: D103
    try:
        first_dt = min(cw.start for cw in request.courseworks)
        last_dt = max(cw.end for cw in request.courseworks)

        first = (first_dt.year, first_dt.month, first_dt.day)
        last = (last_dt.year, last_dt.month, last_dt.day)

        working_intervals = weekly_interval(
            first,
            last,
            request.config.weekly_availability,
        )

        scheduler = Schedule(request.courseworks, working_intervals)

        schedule = {
            f"{cw.module} - {cw.name}": scheduler.get_interval(f"{cw.module} - {cw.name}")
            for cw in request.courseworks
        }
    except ValueError as err:
        raise HTTPException(
            status_code=400,
            detail=str(err),
        ) from err
    except KeyError as err:
        raise HTTPException(
            status_code=500,
            detail=f"Internal scheduling error: missing key {err!s}",
        ) from err
    else:
        return {
            "strategy": "EDF",
            "schedule": schedule,
        }


@app.post("/schedule/{img_format}", response_class=Response)
def create_schedule_graph(request: ScheduleRequest, img_format: ChartFormat = ChartFormat.PNG) -> Response:
    """Returns a schedule chart based on the provided coursework and working intervals."""
    # hardcoded in for now
    working_intervals = daily_interval((2026, 1, 19), (2026, 1, 21), [(8, 13), (14, 18)])

    scheduler = Schedule(request.courseworks, working_intervals)
    schedule_for_chart = [(cw, scheduler.get_interval(f"{cw.module} - {cw.name}")) for cw in request.courseworks]

    return Response(content=plot_schedule(schedule_for_chart, img_format), media_type=img_format.media_type())
