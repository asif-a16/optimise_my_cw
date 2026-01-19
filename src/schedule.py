import datetime as dt
from typing import Self

from src import models


class Coursework:
    """Internal class representing a piece of coursework for the scheduling algorithm."""

    course_name: str
    course_id: int
    coursework_name: str
    release_date: dt.datetime
    due_date: dt.datetime
    duration: int
    work_intervals: list[tuple[dt.datetime, dt.datetime]]

    @classmethod
    def from_api_coursework(cls, coursework: models.Coursework) -> Self:
        """Constructor changing API Coursework to the internal object expected by the scheduling algorithm."""
        return cls(
            coursework.name,
            0,  # where to get course ID???
            "", # where to get coursework name
            coursework.start,
            coursework.end,
            coursework.expected_time,
        )

    def __init__(  # noqa: PLR0913
        self,
        course_name: str,
        course_id: int,
        coursework_name: str,
        release_date: dt.datetime,
        due_date: dt.datetime,
        duration: int,
    ) -> None:
        """Docstinrg."""
        self.course_name = course_name
        self.course_id = course_id
        self.coursework_name = coursework_name
        self.release_date = release_date
        self.due_date = due_date
        self.duration = duration
        self.work_intervals = []

def edf_schedule_api(
        courseworks: list[models.Coursework],
        working_intervals: list[tuple[dt.datetime, dt.datetime]],
) -> list[Coursework]:
    """Overload for edf_schedule called by the api."""
    return edf_schedule(
        [Coursework.from_api_coursework(cw) for cw in courseworks],
        working_intervals,
    )

def edf_schedule(
    courseworks: list[Coursework],
    working_intervals: list[tuple[dt.datetime, dt.datetime]],
) -> list[Coursework]:
    """Earliest Deadline First Scheduler - Assumes there are enough intervals to finish all pieces of coursework."""
    remaining_time = {cw: cw.duration for cw in courseworks}

    for work_start, work_end in working_intervals:
        current_time = work_start
        while current_time < work_end:
            available = [cw for cw in courseworks if cw.release_date <= current_time and remaining_time[cw] > 0]

            if not available:
                next_release = min(
                    (cw.release_date for cw in courseworks if cw.release_date > current_time),
                    default=work_end,
                )
                current_time = min(next_release, work_end)
                continue

            cw = min(available, key=lambda cw: (cw.due_date, remaining_time[cw], cw.course_id))

            finish_time = current_time + dt.timedelta(hours=remaining_time[cw])
            next_release = min(
                (cw.release_date for cw in courseworks if cw.release_date > current_time),
                default=work_end,
            )

            interval_end = min(finish_time, next_release, work_end)

            if interval_end > current_time:
                cw.work_intervals.append((current_time, interval_end))
                worked_hours = (interval_end - current_time).total_seconds() / 3600
                remaining_time[cw] -= worked_hours
                current_time = interval_end
            else:
                break

    return courseworks
