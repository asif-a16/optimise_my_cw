import datetime
from collections.abc import Sequence
from enum import IntEnum
from typing import NamedTuple, Self

ScheduledIntervals = list[tuple[datetime.datetime, datetime.datetime]]


class DayOfWeek(IntEnum):
    """Days of the Week, for validation."""

    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6


class DailyInterval(NamedTuple):
    """Configuration for a daily working interval.

    Attributes:
        start_hour: Starting hour (0-23)
        end_hour: Ending hour (0-23)
    """

    start_hour: int
    end_hour: int

    Config = Sequence[Self]

    @staticmethod
    def create(
        first: datetime.datetime,
        last: datetime.datetime,
        intervals: Config,
    ) -> ScheduledIntervals:
        """Provides intervals for a range of dates with the same daily interval."""
        result: ScheduledIntervals = []
        start_date, end_date = _extract_date_range(first, last)

        current_date = start_date

        while current_date <= end_date:
            for interval in intervals:
                result.append(
                    _create_datetime_interval(
                        current_date,
                        interval.start_hour,
                        interval.end_hour,
                    ),
                )
            current_date += datetime.timedelta(days=1)
        return result


class WeeklyInterval(NamedTuple):
    """Configuration for a weekly working interval.

    Attributes:
        day_of_week: Day of the week (DayOfWeek enum: MONDAY=0 through SUNDAY=6)
        start_hour: Starting hour (0-23)
        end_hour: Ending hour (0-23)
    """

    day_of_week: DayOfWeek
    start_hour: int
    end_hour: int

    Config = Sequence[Self]

    @staticmethod
    def create(
        first: datetime.datetime,
        last: datetime.datetime,
        intervals: Config,
    ) -> ScheduledIntervals:
        """Provides intervals for a range of dates with the same weekly interval."""
        result: ScheduledIntervals = []
        start_date, end_date = _extract_date_range(first, last)

        current_date = start_date

        while current_date <= end_date:
            day_of_week = current_date.weekday()
            for interval in intervals:
                if interval.day_of_week == day_of_week:
                    result.append(
                        _create_datetime_interval(
                            current_date,
                            interval.start_hour,
                            interval.end_hour,
                        ),
                    )
            current_date += datetime.timedelta(days=1)
        return result


def _extract_date_range(
    first: datetime.datetime,
    last: datetime.datetime,
) -> tuple[datetime.date, datetime.date]:
    """Extract date range from datetime boundaries."""
    return first.date(), last.date()


def _create_datetime_interval(
    date: datetime.date,
    start_hour: int,
    end_hour: int,
) -> tuple[datetime.datetime, datetime.datetime]:
    """Create a datetime interval for a specific date and hour range."""
    return (
        datetime.datetime.combine(date, datetime.time(start_hour)),
        datetime.datetime.combine(date, datetime.time(end_hour)),
    )
