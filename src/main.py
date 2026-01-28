from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles

from src.chart import ChartFormat, plot_schedule
from src.models import Config, Coursework, Module, ScheduleRequest
from src.repository import ModuleRepository
from src.schedule import ScheduleResult, compute_schedule

app = FastAPI()

# for calendar visualization
# repository initialization and mock data
repo = ModuleRepository()

def populate_dummy_data() -> None:
    """Populates the repository with initial mock data.

    In a real production environment, this would come from a database.
    """
    # Module 1: Deep Learning
    dl = Module(name="Deep Learning", module_code="COMP70001")
    dl.courseworks = [
        Coursework(
            name="Lab 1: Neural Networks",
            module="Deep Learning",
            expected_time=120,
            start="2026-01-28T09:00:00",
            end="2026-01-30T17:00:00",
        ),
        Coursework(
            name="Coursework 1: CNNs",
            module="Deep Learning",
            expected_time=300,
            start="2026-02-01T09:00:00",
            end="2026-02-10T17:00:00",
        ),
    ]
    repo.add_module(dl)

    # Module 2: Robotics
    robotics = Module(name="Robotics", module_code="COMP70002")
    robotics.courseworks = [
        Coursework(
            name="Robot Motion",
            module="Robotics",
            expected_time=180,
            start="2026-01-29T10:00:00",
            end="2026-02-05T17:00:00",
        ),
    ]
    repo.add_module(robotics)

    # Module 3: Computer Vision
    cv = Module(name="Computer Vision", module_code="COMP70003")
    cv.courseworks = [
        Coursework(
            name="Image Filtering Quiz",
            module="Computer Vision",
            expected_time=60,
            start="2026-01-30T10:00:00",
            end="2026-01-30T12:00:00",
        ),
    ]
    repo.add_module(cv)

# Populate data immediately upon startup
populate_dummy_data()

## end of initializtion
@app.get("/schedule/calendar")
def get_calendar_events() -> dict:
    """Retrieve all courseworks and compute the optimal schedule.

    Returns events formatted for the frontend calendar.
    This replaces the need for the frontend to send a POST body.
    """
    try:
        # A. Retrieve all modules from storage
        all_modules = repo.get_all_modules()

        # B. Flatten courseworks into a single list
        all_courseworks: list[Coursework] = []
        for module in all_modules:
            for cw in module.courseworks:
                # Ensure the module name is set for color coding in the frontend
                if not cw.module:
                    cw.module = module.name
                all_courseworks.append(cw)

        if not all_courseworks:
             return {"events": []}

        # C. Define Default Configuration
        # Since this is a GET request, we use default working hours (Mon-Fri, 9-5)
        # In the future, this config could be fetched from a UserConfig repository
        default_config = Config(
            weekly_availability=[[day, 9, 17] for day in range(5)], # 0=Mon, ..., 4=Fri
        )

        # D. Create Internal Request Object
        internal_request = ScheduleRequest(
            courseworks=all_courseworks,
            config=default_config,
        )

        # E. Compute Schedule & Convert to Events
        schedule_instance = compute_schedule(internal_request)
        events = schedule_instance.to_calendar_events()


        return {"events": events} # NOQA: TRY300

    except ValueError as err:
        # Handle scheduling errors (e.g., impossible deadlines)
        raise HTTPException(
            status_code=400,
            detail=str(err),
        ) from err
    except Exception as e:
        # Handle unexpected server errors
        raise HTTPException(
            status_code=500,
            detail=f"Internal Server Error: {e!s}",
        ) from e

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
