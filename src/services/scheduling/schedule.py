import datetime as dt
from collections import defaultdict
from collections.abc import Callable

from src.data.models import scheduler as models
from src.util.datetime_helpers import (
    ScheduledIntervals,
    WeeklyInterval,
    WorkingIntervals,
    capped_working_intervals,
)

ScheduleKey = str
ScheduleResult = dict[ScheduleKey, ScheduledIntervals]

SchedulerFn = Callable[
    [list[models.Coursework], WorkingIntervals, int ],
    ScheduleResult,
]


class NoValidScheduleError(ValueError):
    """Raised when courseworks cannot be scheduled within the given intervals."""


def _coursework_datetime_window(
    courseworks: list[models.Coursework],
) -> tuple[dt.datetime, dt.datetime]:
    start_dt = min(cw.start for cw in courseworks)
    end_dt = max(cw.end for cw in courseworks)
    return start_dt, end_dt


def apply_buffer(courseworks: list[models.Coursework], buffer_days: int) -> list[models.Coursework]:
    """Apply a buffer to the end dates of a list of courseworks.

    Args:
        courseworks: The list of courseworks to apply the buffer to.
        buffer_days: The number of days to move the end dates up by.

    Returns:
        A new list of courseworks with the end dates moved up by the buffer amount.
    """
    return [
        coursework.model_copy(update={"end": coursework.end - dt.timedelta(days=buffer_days)})
        for coursework in courseworks
    ]

def edf_schedule(
    courseworks: list[models.Coursework],
    working_intervals: WorkingIntervals,
    buffer: int = 0,
) -> ScheduleResult:
    """Summary: Earliest Deadline First Scheduler - Assumes schedule is possible.

    Args:
        courseworks: List of courseworks to schedule.
        working_intervals: List of available working timeslots to schedule the courseworks.
        buffer: Number of days to move the end dates up by.

    Returns:
        A dictionary mapping "<module> - <coursework>" to scheduled timeslots.

    """
    courseworks = apply_buffer(courseworks, buffer)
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
                worked_minutes: int = (interval_end - current_time).total_seconds() // 60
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
            raise NoValidScheduleError(msg)

    for i, cw in enumerate(courseworks):
        if intervals_by_index[i]:
            last_finish = intervals_by_index[i][-1][1]
            if last_finish > cw.end:
                msg = f"""
                Coursework '{cw.name}' from module '{cw.module}' finishes at {last_finish},
                which is after its deadline ({cw.end}).
                """
                raise NoValidScheduleError(msg)

    schedule: ScheduleResult = {}
    for i, cw in enumerate(courseworks):
        key = f"{cw.module} - {cw.name}"
        if key in schedule:
            msg = f"Duplicate coursework key detected: '{key}'. Coursework 'module' + 'name' must be unique."
            raise NoValidScheduleError(msg)
        schedule[key] = intervals_by_index[i]

    return schedule


def minmaxxed_schedule(
    courseworks: list[models.Coursework],
    working_intervals: WorkingIntervals,
    buffer: int  = 0,
) -> ScheduleResult:
    """Summary: Schedule courseworks to minimise the maximum daily workload.

    Uses 15-minute quantisation, prefers blocks >= 1 hour, and spreads
    work as evenly as possible across days. EDF is used as a tie-breaker.

    Args:
        courseworks: list of Coursework to be scheduled
        working_intervals: the time intervals where work can be done
        buffer: Number of days to move the end dates up by.

    Returns:
        A dictionary mapping "<module> - <coursework>" to scheduled timeslots.
    """
    daily_totals: dict[dt.date, int] = defaultdict(int)

    for start, end in working_intervals:
        day = start.date()
        daily_totals[day] += int((end - start).total_seconds() // 60)

    max_daily = max(daily_totals.values())

    # lower bound: at least one quantum
    daily_limit = 60

    while daily_limit <= max_daily:
        capped = capped_working_intervals(
            working_intervals,
            daily_limit_minutes=daily_limit,
        )

        try:
            return edf_schedule(courseworks, capped, buffer)
        except NoValidScheduleError:
            daily_limit += 15

    msg = "No feasible schedule"
    raise NoValidScheduleError(msg)


def procrastination_schedule(
        courseworks: list[models.Coursework],
        working_intervals: WorkingIntervals,
        buffer: int = 0,
) -> ScheduleResult:
    """Summary: Procrastination Scheduler - Schedules work as late as possible.

    Processes courseworks in reverse chronological order by deadline, scheduling each
    as late as possible while respecting deadlines and release dates. For tied deadlines,
    courseworks with earlier release dates are prioritised, followed by module name.

    Args:
        courseworks: list of Coursework to be scheduled
        working_intervals: the time intervals where work can be done
        buffer: Number of days to move the end dates up by.

    Returns:
        A dictionary mapping "<module> - <coursework>" to scheduled timeslots.
    """
    # Adjust deadlines, moving them earlier depending on the buffer value
    courseworks = apply_buffer(courseworks, buffer)

    remaining_time: list[int] = [cw.expected_time for cw in courseworks]
    intervals_by_index: list[ScheduledIntervals] = [[] for _ in courseworks]

    # Sort courseworks by:
    # 1. Latest start date (handles strictly constrained release dates first)
    # 2. Earliest deadline (keeps tied tasks as close to their deadlines as possible)
    # 3. Module name (tie-breaker)
    sorted_indices = sorted(
        range(len(courseworks)),
        key=lambda x: (
            -courseworks[x].start.timestamp(),
            courseworks[x].end.timestamp(),
            courseworks[x].module,
        ),
    )

    # Process work intervals in reverse
    for work_start, work_end in reversed(working_intervals):
        current_time = work_end

        while current_time > work_start:
            available_indices = [
                i
                for i in sorted_indices
                if courseworks[i].start < current_time and courseworks[i].end >= current_time and remaining_time[i] > 0
            ]

            if not available_indices:
                # Find the latest deadline before current_time
                latest_deadline = max(
                    (cw.end for i, cw in enumerate(courseworks) if cw.end < current_time and remaining_time[i] > 0),
                    default=work_start,
                )
                current_time = max(latest_deadline, work_start)
                continue

            i = available_indices[0]

            start_time = current_time - dt.timedelta(minutes=remaining_time[i])

            start_time = max(start_time, courseworks[i].start)

            latest_earlier_deadline = max(
                (cw.end for j, cw in enumerate(courseworks) if remaining_time[j] > 0 and cw.end < current_time),
                default=work_start,
            )
            start_time = max(start_time, latest_earlier_deadline)

            interval_start = max(start_time, work_start)

            if interval_start < current_time:
                intervals_by_index[i].insert(0, (interval_start, current_time))
                worked_minutes: int = (current_time - interval_start).total_seconds() // 60
                remaining_time[i] -= worked_minutes
                current_time = interval_start
            else:
                break

    # Check if all courseworks were scheduled
    for i, cw in enumerate(courseworks):
        if remaining_time[i] > 0:
            msg = f"""
            Cannot schedule coursework '{cw.name}' from module '{cw.module}' (due {cw.end}).
            Insufficient time: {remaining_time[i]:.1f} minutes remaining after all working intervals.
            """
            raise NoValidScheduleError(msg)

    for i, cw in enumerate(courseworks):
        if intervals_by_index[i]:
            last_finish = intervals_by_index[i][-1][1]
            if last_finish > cw.end:
                msg = f"""
                Coursework '{cw.name}' from module '{cw.module}' finishes at {last_finish},
                which is after its deadline ({cw.end}).
                """
                raise NoValidScheduleError(msg)

    # Build the result dictionary
    schedule: ScheduleResult = {}
    for i, cw in enumerate(courseworks):
        key = f"{cw.module} - {cw.name}"
        if key in schedule:
            msg = f"Duplicate coursework key detected: '{key}'. Coursework 'module' + 'name' must be unique."
            raise NoValidScheduleError(msg)
        schedule[key] = intervals_by_index[i]

    return schedule


def compute_schedule(
    request: models.ScheduleRequest,
    *,
    scheduler_fn: SchedulerFn = edf_schedule,
) -> "Schedule":
    """Produce a schedule for the given request.

    Orchestrates timeframe selection + interval generation, then delegates
    allocation to the configured scheduler.
    """
    courseworks = request.courseworks
    if not courseworks:
        msg = "No courseworks provided"
        raise ValueError(msg)

    start_dt, end_dt = _coursework_datetime_window(courseworks)
    working_intervals = WeeklyInterval.create(start_dt, end_dt, request.config.weekly_availability)

    return Schedule(courseworks, working_intervals, scheduler_type=scheduler_fn, buffer = request.config.buffer)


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
        buffer: int  =  0,
    ) -> None:
        """Initialize a Schedule with courseworks and working intervals.

        Args:
            courseworks: List of courseworks to schedule.
            working_intervals: List of available working timeslots.
            scheduler_type: The scheduling algorithm to use (defaults to edf_schedule).
            buffer: Number of days to move deadlines earlier as a safety margin.

        """
        self.courseworks = courseworks
        self.working_intervals = working_intervals
        self.scheduler_type = scheduler_type

        self.schedule: ScheduleResult = self.scheduler_type(
            self.courseworks,
            self.working_intervals,
            buffer = buffer,
        )

        self.metadata = {self._key_for(cw): cw for cw in self.courseworks}

    @staticmethod
    def _key_for(coursework: models.Coursework) -> ScheduleKey:
        return f"{coursework.module} - {coursework.name}"

    def get_interval(self, coursework: models.Coursework) -> ScheduledIntervals:
        """Get scheduled intervals for a coursework.

        Args:
            coursework: Coursework model instance.

        Returns:
            Scheduled intervals for the coursework.

        Raises:
            KeyError: If the derived coursework key does not exist in the schedule.
        """
        return self.schedule[self._key_for(coursework)]

    def get_schedule(self) -> ScheduleResult:
        """Return the full schedule mapping."""
        return self.schedule

    def to_calendar_events(self) -> list[dict]:
        """Convert scheduled intervals to calendar event format.

        Returns:
            A list of calendar events representing the scheduled intervals.
        """
        events = []

        # Fixed color palette for consistent module coloring
        color_palette = [
            "#5DADE2",  # Soft Blue
            "#58D68D",  # Soft Green
            "#F5B041",  # Soft Orange
            "#AF7AC5",  # Soft Purple
            "#EC7063",  # Soft Red
            "#48C9B0",  # Teal
            "#F4D03F",  # Yellow
            "#EB984E",  # Bronze
            "#8E44AD",  # Deep Purple
            "#566573",  # Charcoal Grey
        ]

        # Identify unique modules to map them to specific colors
        unique_modules = sorted({cw.module for cw in self.courseworks})

        # Create a map of module names to hex colors
        module_colors = {module: color_palette[i % len(color_palette)] for i, module in enumerate(unique_modules)}

        for key, intervals in self.schedule.items():
            cw_obj = self.metadata[key]
            # Get assigned color, default to grey if not found
            bg_color = module_colors.get(cw_obj.module, "#85929E")

            total_target_mins = cw_obj.expected_time
            running_progress = 0

            # Sort intervals by start time to ensure cumulative progress is calculated in order
            sorted_intervals = sorted(intervals, key=lambda x: x[0])

            for start, end in sorted_intervals:
                # Calculate duration of this specific block in minutes
                block_duration_mins = int((end - start).total_seconds() // 60)

                # Update cumulative progress
                running_progress += block_duration_mins

                # Create a concise progress string (e.g., "120 / 600 mins")
                progress_display = f"{running_progress} / {total_target_mins} mins"

                events.append(
                    {
                        "id": key,
                        "title": cw_obj.name,
                        "start": start.isoformat(),
                        "end": end.isoformat(),
                        "backgroundColor": bg_color,
                        "borderColor": bg_color,
                        "textColor": "#FFFFFF",
                        "extendedProps": {
                            "module": cw_obj.module,
                            "deadline": cw_obj.end.isoformat(),
                            # Simplified data for the tooltip
                            "block_duration": block_duration_mins,
                            "progress_display": progress_display,
                        },
                    },
                )

        return events
