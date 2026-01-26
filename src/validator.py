from collections import defaultdict
from datetime import timedelta

from exceptions import WorkloadException
from models import Module


class Validator:
    """Static utility class for validating schedule feasibility."""

    # Daily limit in minutes (6 hours * 60 minutes)
    DEFAULT_LIMIT_MINUTES = 6 * 60

    @staticmethod
    def check_conflict(selected_modules: list[Module], daily_limit_minutes: int | None = None) -> None:
        """Full-Scan Mode: Calculates the workload for all dates and reports all conflicts
        at the end, rather than failing on the first conflict.

        Args:
            selected_modules: A list of Module objects selected by the student.
            daily_limit_minutes: The daily workload limit in minutes.
                                 Defaults to DEFAULT_LIMIT_MINUTES if None.

        Raises:
            WorkloadException: If the daily workload limit is exceeded on any day.
                               The exception object will contain a 'conflict_details' attribute.
        """
        limit = daily_limit_minutes or Validator.DEFAULT_LIMIT_MINUTES

        # Initialize data structures
        # For calculation {date: total_minutes}
        daily_schedule = defaultdict(float)
        # For detailed reporting {date: list of task_details}
        daily_breakdown = defaultdict(list)

        for module in selected_modules:
            for cw in module.courseworks:
                # Calculate duration including the end date (+1 day)
                duration_days = (cw.end.date() - cw.start.date()).days + 1

                # Calculate daily effort required (in minutes)
                daily_effort = cw.expected_time / duration_days

                for i in range(duration_days):
                    current_day = cw.start.date() + timedelta(days=i)

                    # Accumulate time
                    daily_schedule[current_day] += daily_effort

                    # Record details (to track which task contributed to the load)
                    daily_breakdown[current_day].append({
                        "module": module.name,
                        "coursework": cw.name,
                        "minutes": daily_effort,
                    })

        # Conflict Analysis
        conflicts = {}  # Key: date, Value: Detailed Info dictionary

        # Sort dates to ensure the report is chronological
        sorted_dates = sorted(daily_schedule.keys())

        for day in sorted_dates:
            total_minutes = daily_schedule[day]
            if total_minutes > limit:
                # Conflict detected: record detailed statistics
                conflicts[day] = {
                    "total_hours": total_minutes / 60.0,
                    "limit_hours": limit / 60.0,
                    "overload_percentage": f"{((total_minutes - limit) / limit) * 100:.1f}%",
                    "contributing_tasks": daily_breakdown[day],  # List of all overlapping tasks on this day
                }

        # Result Reporting
        if conflicts:
            # Create a human-readable summary message
            # Fix RUF015: Use next(iter()) instead of list(...)[0]
            first_conflict_day = next(iter(conflicts))
            msg = (
                f"Workload Limit Exceeded on {len(conflicts)} days. "
                f"First conflict on {first_conflict_day}: "
                f"{conflicts[first_conflict_day]['total_hours']:.1f}h "
                f"(Limit: {conflicts[first_conflict_day]['limit_hours']:.1f}h)"
            )

            # Create the exception and attach the detailed data
            exc = WorkloadException(msg)
            exc.conflict_details = conflicts  # Attach the full dictionary to the exception object
            raise exc
