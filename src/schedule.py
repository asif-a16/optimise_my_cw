import datetime
from typing import List

from src.coursework import Coursework

# Earliest Deadline First Scheduler - Assumes there are enough intervals to finish all pieces of coursework.
def edf_schedule(courseworks: List[Coursework],
                 working_intervals: List[tuple[datetime.datetime, datetime.datetime]]
                 ) -> List[Coursework]:
    remaining_time = {cw: cw.duration for cw in courseworks}

    for work_start, work_end in working_intervals:
        current_time = work_start
        while current_time < work_end:
            available = [
                cw for cw in courseworks
                if cw.release_date <= current_time and remaining_time[cw] > 0
            ]

            if not available:
                next_release = min((cw.release_date for cw in courseworks if cw.release_date > current_time), default = work_end)
                current_time = min(next_release, work_end)
                continue

            cw = min(available, key=lambda cw: (cw.due_date, remaining_time[cw], cw.course_id))

            finish_time = current_time + datetime.timedelta(hours = remaining_time[cw])
            next_release = min((cw.release_date for cw in courseworks if cw.release_date > current_time), default = work_end)

            interval_end = min(finish_time, next_release, work_end)

            if interval_end > current_time:
                cw.work_intervals.append((current_time, interval_end))
                worked_hours = (interval_end - current_time).total_seconds() / 3600
                remaining_time[cw] -= worked_hours
                current_time = interval_end
            else:
                break

    return courseworks