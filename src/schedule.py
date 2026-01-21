import datetime as dt
from src import models

def edf_schedule(
    courseworks: list[models.Coursework],
    working_intervals: list[tuple[dt.datetime, dt.datetime]],
) -> list[tuple[models.Coursework, list[tuple[dt.datetime, dt.datetime]]]]:

    """
    Earliest Deadline First Scheduler - Assumes there are enough intervals to finish all pieces of coursework.

    Args:
        courseworks: List of courseworks to schedule.
        working_intervals: List of available working timeslots to schedule the courseworks.

    Returns:
        A list of tuples mapping courseworks to their scheduled timeslots.
    """
    remaining_time = {cw: cw.expected_time for cw in courseworks}

    work_intervals: list[tuple[models.Coursework, list[tuple[dt.datetime, dt.datetime]]]] = [(cw, []) for cw in courseworks]

    # Creates a mapping from coursework to its index in work_intervals for O(1) lookup
    cw_to_index = {cw: i for i, (cw, _) in enumerate(work_intervals)}

    for work_start, work_end in working_intervals:
        current_time = work_start
        while current_time < work_end:
            available = [cw for cw in courseworks if cw.start <= current_time and remaining_time[cw] > 0]

            if not available:
                next_release = min(
                    (cw.start for cw in courseworks if cw.start > current_time),
                    default=work_end,
                )
                current_time = min(next_release, work_end)
                continue

            cw = min(available, key=lambda cw: (cw.end, remaining_time[cw], cw.course_id))

            finish_time = current_time + dt.timedelta(hours=remaining_time[cw])
            next_release = min(
                (cw.start for cw in courseworks if cw.start > current_time),
                default=work_end,
            )

            interval_end = min(finish_time, next_release, work_end)

            if interval_end > current_time:
                i = cw_to_index[cw]
                work_intervals[i][1].append((current_time, interval_end))
                worked_minutes = (interval_end - current_time).total_seconds() / 60
                remaining_time[cw] -= worked_minutes
                current_time = interval_end
            else:
                break

    return work_intervals
