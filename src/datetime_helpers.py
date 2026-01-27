import datetime
from typing import NamedTuple

ScheduledIntervals = list[tuple[datetime.datetime, datetime.datetime]]


class DailyInterval(NamedTuple):
    """Configuration for a daily working interval.

    Attributes:
        start_hour: Starting hour (0-23)
        end_hour: Ending hour (0-23)
    """

    start_hour: int
    end_hour: int


DailyIntervalConfig = list[DailyInterval]


class WeeklyInterval(NamedTuple):
    """Configuration for a weekly working interval.

    Attributes:
        day_of_week: Day of the week (0=Monday, 6=Sunday)
        start_hour: Starting hour (0-23)
        end_hour: Ending hour (0-23)
    """
    day_of_week: int
    start_hour: int
    end_hour: int


WeeklyIntervalConfig = list[WeeklyInterval]


def daily_interval(
    first: datetime.datetime,
    last: datetime.datetime,
    intervals: DailyIntervalConfig,
) -> ScheduledIntervals:
    """Provides intervals for a range of dates with the same daily interval."""
    result: ScheduledIntervals = []
    start_date = first.date()
    end_date = last.date()

    current_date = start_date

    while current_date <= end_date:
        for start_h, end_h in intervals:
            result.append(
                (
                    datetime.datetime.combine(current_date, datetime.time(start_h)),
                    datetime.datetime.combine(current_date, datetime.time(end_h)),
                ),
            )
        current_date += datetime.timedelta(days=1)
    return result


def weekly_interval(
    first: datetime.datetime,
    last: datetime.datetime,
    intervals: WeeklyIntervalConfig,
) -> ScheduledIntervals:
    """Provides intervals for a range of dates with the same weekly interval."""
    result: ScheduledIntervals = []
    start_date = first.date()
    end_date = last.date()

    current_date = start_date

    while current_date <= end_date:
        day_of_week = current_date.weekday()
        for day, start_h, end_h in intervals:
            if day == day_of_week:
                result.append(
                    (
                        datetime.datetime.combine(current_date, datetime.time(start_h)),
                        datetime.datetime.combine(current_date, datetime.time(end_h)),
                    ),
                )
        current_date += datetime.timedelta(days=1)
    return result
