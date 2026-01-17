import datetime
from typing import List

from src.coursework import Coursework

def edf_schedule(courseworks: List[Coursework],
                 working_intervals: List[tuple[datetime.datetime, datetime.datetime]]
                 ):
    """
    Earliest Deadline First Scheduler.

    Args:
        courseworks: A list of Coursework that need to be completed.
        working_intervals: A list of tuples (of datetime) describing the working intervals.

    Returns:
        Nothing - this program changes the courseworks provided in the list.

    Notes:
        If two or more Coursework have the same deadline, the one with the smallest time remaining is completed first.
        If two or more Coursework have the same deadline and time remaining, the one with the lowest Course ID is completed first.
    """

    # Stores the remaining time for the coursework
    remaining_time = {cw: cw.duration for cw in courseworks}

    # Loops through each work interval
    for work_start, work_end in working_intervals:
        current_time = work_start
        while current_time < work_end:
            # Stores courseworks that are available to be worked on
            available = [
                cw for cw in courseworks
                if cw.release_date <= current_time and remaining_time[cw] > 0
            ]

            # If there are no courseworks available, no work is set until the next coursework is released or
            # when the work interval ends, whichever comes first.
            if not available:
                next_release = min((cw.release_date for cw in courseworks if cw.release_date > current_time), default = work_end)
                current_time = min(next_release, work_end)
                continue

            # If there is something available, the one with the earliest due date is done first.
            # If there is a tie, the one with the shortest remaining time is done first.
            # If there is still a tie, the one with the first course ID is done first.
            coursework = min(available, key=lambda cw: (cw.due_date, remaining_time[cw], cw.course_id))

            # The current work interval is stopped at the earliest of the three following events:
            # - The coursework is finished
            # - A coursework with an earlier deadline is released
            # - The work interval ends
            finish_time = current_time + datetime.timedelta(hours = remaining_time[coursework])
            next_earlier_deadline_release = min((cw.release_date for cw in courseworks
                                                 if (cw.release_date > current_time and coursework.due_date > cw.due_date)),
                                                default = work_end)
            interval_end = min(finish_time, next_earlier_deadline_release, work_end)

            # Adds the work interval to the Coursework,
            # adjusts the remaining time for the coursework,
            # and the current time is adjusted
            if interval_end > current_time:
                coursework.work_intervals.append((current_time, interval_end))
                worked_hours = (interval_end - current_time).total_seconds() // 3600
                remaining_time[coursework] -= worked_hours
                current_time = interval_end
            else:
                break

    return courseworks