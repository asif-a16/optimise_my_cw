import datetime as dt
from collections.abc import Callable

from src import models
from src.datetime_helpers import weekly_interval

TimeInterval = tuple[dt.datetime, dt.datetime]
WorkingIntervals = list[TimeInterval]

ScheduledIntervals = list[TimeInterval]
ScheduleKey = str
ScheduleResult = dict[ScheduleKey, ScheduledIntervals]

SchedulerFn = Callable[
    [list[models.Coursework], WorkingIntervals],
    ScheduleResult,
]


def edf_schedule(
    courseworks: list[models.Coursework],
    working_intervals: WorkingIntervals,
) -> ScheduleResult:
    """Summary: Earliest Deadline First Scheduler - Assumes schedule is possible.

    Args:
        courseworks: List of courseworks to schedule.
        working_intervals: List of available working timeslots to schedule the courseworks.

    Returns:
        A dictionary mapping "<module> - <coursework>" to scheduled timeslots.
    """
    remaining_time: list[int] = [cw.expected_time for cw in courseworks]

    intervals_by_index: list[ScheduledIntervals] = [[] for _ in courseworks]

    for work_start, work_end in working_intervals:
        current_time = work_start
        while current_time < work_end:
            available_indices = [
                i for i, cw in enumerate(courseworks) if cw.start <= current_time and remaining_time[i] > 0
            ]

            if not available_indices:
                next_release = min(
                    (cw.start for cw in courseworks if cw.start > current_time),
                    default=work_end,
                )
                current_time = min(next_release, work_end)
                continue

            i = min(
                available_indices,
                key=lambda x: (courseworks[x].end, remaining_time[x], courseworks[x].module),
            )

            finish_time = current_time + dt.timedelta(minutes=remaining_time[i])
            next_release = min(
                (cw.start for cw in courseworks if cw.start > current_time),
                default=work_end,
            )

            interval_end = min(finish_time, next_release, work_end)

            if interval_end > current_time:
                intervals_by_index[i].append((current_time, interval_end))
                worked_minutes = (interval_end - current_time).total_seconds() // 60
                remaining_time[i] -= worked_minutes
                current_time = interval_end
            else:
                break

    for i, cw in enumerate(courseworks):
        if remaining_time[i] > 0:
            msg = f"""
            Cannot schedule coursework '{cw.name}' from module '{cw.module}' (due {cw.end}).
            Insufficient time: {remaining_time[i]:.1f} minutes remaining after all working intervals.
            """
            raise ValueError(
                msg,
            )

    schedule: ScheduleResult = {}
    for i, cw in enumerate(courseworks):
        key = f"{cw.module} - {cw.name}"
        if key in schedule:
            msg = (
                "Duplicate coursework key detected: "
                f"'{key}'. Coursework 'module' + 'name' must be unique."
            )
            raise ValueError(msg)
        schedule[key] = intervals_by_index[i]

    return schedule


def compute_schedule(
    request: models.ScheduleRequest,
    *,
    scheduler_type: SchedulerFn = edf_schedule,
) -> ScheduleResult:
    """Run the scheduler algorithm to produce an optimised schedule.

    This is the main orchestration step: it derives the overall scheduling
    timeframe from the provided courseworks, builds working intervals from the
    user's weekly availability, and delegates the actual allocation to the
    scheduler class.
    """
    if not request.courseworks:
        msg = "No courseworks provided"
        raise ValueError(msg)

    first_dt = min(cw.start for cw in request.courseworks)
    last_dt = max(cw.end for cw in request.courseworks)

    first = (first_dt.year, first_dt.month, first_dt.day)
    last = (last_dt.year, last_dt.month, last_dt.day)

    working_intervals = weekly_interval(
        first,
        last,
        request.config.weekly_availability,
    )

    scheduler = Schedule(
        request.courseworks,
        working_intervals,
        scheduler_type=scheduler_type,
    )
    return scheduler.schedule

class Schedule:
    """Manages scheduling of courseworks into available working intervals.

    This class orchestrates the scheduling of courseworks using a configurable
    scheduling algorithm. It generates a schedule mapping each coursework to
    its allocated working timeslots.
    """

    def __init__(
        self,
        courseworks: list[models.Coursework],
        working_intervals: WorkingIntervals,
        scheduler_type: SchedulerFn = edf_schedule,
    ) -> None:
        """Initialize a Schedule with courseworks and working intervals.

        Args:
            courseworks: List of courseworks to schedule.
            working_intervals: List of available working timeslots.
            scheduler_type: The scheduling algorithm to use (defaults to edf_schedule).
        """
        self.courseworks = courseworks
        self.working_intervals = working_intervals
        self.scheduler_type = scheduler_type

        self.schedule: ScheduleResult = self.scheduler_type(
            self.courseworks,
            self.working_intervals,
        )

    def get_interval(self, cw: ScheduleKey) -> ScheduledIntervals:
        """Get scheduled intervals for a coursework key.

        Args:
            cw: Coursework key in the form "<module> - <coursework>".

        Returns:
            Scheduled intervals for the coursework.

        Raises:
            KeyError: If the coursework key does not exist in the schedule.
        """
        return self.schedule[cw]
