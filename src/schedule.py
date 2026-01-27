import datetime as dt

from src import models

schedule_t = list[tuple[models.Coursework, list[tuple[dt.datetime, dt.datetime]]]]

def edf_schedule(
    courseworks: list[models.Coursework],
    working_intervals: list[tuple[dt.datetime, dt.datetime]],
) -> schedule_t:
    """Summary: Earliest Deadline First Scheduler - Assumes schedule is possible.

    Args:
        courseworks: List of courseworks to schedule.
        working_intervals: List of available working timeslots to schedule the courseworks.

    Returns:
        A list of tuples mapping courseworks to their scheduled timeslots.
    """
    remaining_time: list[int] = [cw.expected_time for cw in courseworks]

    work_intervals: list[tuple[models.Coursework, list[tuple[dt.datetime, dt.datetime]]]] = [
        (cw, []) for cw in courseworks
    ]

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
            # cw = courseworks[i]  # noqa: ERA001

            finish_time = current_time + dt.timedelta(minutes=remaining_time[i])
            next_release = min(
                (cw.start for cw in courseworks if cw.start > current_time),
                default=work_end,
            )

            interval_end = min(finish_time, next_release, work_end)

            if interval_end > current_time:
                work_intervals[i][1].append((current_time, interval_end))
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

    return work_intervals

def to_calendar_events(self) -> list[dict]: # noqa: ANN001
    """Convert scheduled intervals to calendar event format.

    Returns:
        A list of calendar events representing the scheduled intervals.
    """
    events = []
    for key, intervals in self.schedule.items():
        # key is {Module} - {CW name}
        cw_obj = self.metadata[key]
        # can use metadata assign different colous for different modules later

        #simple colour logic
        bg_color = "#3788d8"  # Default blue
        if "Math" in cw_obj.module:
            bg_color = "#ff5733"  # Red for Math
        elif "Deep Learning" in cw_obj.module:
            bg_color = "#33ff57"  # Green for Deep Learning
        elif "Robotics" in cw_obj.module:
            bg_color = "#f1c40f"  # Yellow for Physics

        for start, end in intervals:
            events.append({
                    "id": key,
                    "title": key,
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                    "backgroundColor": bg_color,
                    "borderColor": bg_color,
                })
    return events

