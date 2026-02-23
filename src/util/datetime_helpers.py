import datetime
from collections import defaultdict
from collections.abc import Sequence
from enum import IntEnum
from typing import NamedTuple, Self

TimeInterval = tuple[datetime.datetime, datetime.datetime]
ScheduledIntervals = list[TimeInterval]
WorkingIntervals = list[TimeInterval]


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
        start_date, end_date, tzinfo = _extract_date_range(first, last)

        current_date = start_date

        while current_date <= end_date:
            for interval in intervals:
                result.append(
                    _create_datetime_interval(
                        current_date,
                        interval.start_hour,
                        interval.end_hour,
                        tzinfo=tzinfo,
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
        start_date, end_date, tzinfo = _extract_date_range(first, last)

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
                            tzinfo=tzinfo,
                        ),
                    )
            current_date += datetime.timedelta(days=1)
        return result


def _extract_date_range(
    first: datetime.datetime,
    last: datetime.datetime,
) -> tuple[datetime.date, datetime.date, datetime.tzinfo | None]:
    """Extract date range and tzinfo from datetime boundaries."""
    if first.tzinfo != last.tzinfo:
        msg = "Start and end datetimes must share the same tzinfo"
        raise ValueError(msg)
    return first.date(), last.date(), first.tzinfo


def _create_datetime_interval(
    date: datetime.date,
    start_hour: int,
    end_hour: int,
    tzinfo: datetime.tzinfo | None = None,
) -> TimeInterval:
    """Create a datetime interval for a specific date and hour range."""
    start = datetime.datetime.combine(date, datetime.time(start_hour))
    end = datetime.datetime.combine(date, datetime.time(end_hour))
    if tzinfo is not None:
        start = start.replace(tzinfo=tzinfo)
        end = end.replace(tzinfo=tzinfo)
    return start, end


def _group_working_intervals_by_day(working_intervals: WorkingIntervals) -> dict[datetime.date, WorkingIntervals]:
    by_day: dict[datetime.date, WorkingIntervals] = defaultdict(list)
    for start, end in working_intervals:
        by_day[start.date()].append((start, end))
    return by_day


def capped_working_intervals(
    working_intervals: WorkingIntervals,
    daily_limit_minutes: int,
) -> WorkingIntervals:
    """Truncate working intervals so that no calendar day exceeds the given limit."""
    by_date = _group_working_intervals_by_day(working_intervals)

    result: WorkingIntervals = []

    for intervals in by_date.values():
        used = 0
        for start, end in sorted(intervals):
            if used >= daily_limit_minutes:
                break

            available = int((end - start).total_seconds() // 60)
            take = min(available, daily_limit_minutes - used)

            if take > 0:
                result.append(
                    (start, start + datetime.timedelta(minutes=take)),
                )
                used += take

    return result


def normalise_datetime(value: datetime.datetime) -> datetime.datetime:
    """Normalize naive datetime objects to UTC.

    If the datetime is naive (no timezone info), add UTC timezone.
    If it's already aware, return as-is.

    Args:
        value: The datetime to normalize

    Returns:
        A timezone-aware datetime in its original timezone (or UTC if naive)
    """
    if value.tzinfo is None:
        return value.replace(tzinfo=datetime.UTC)
    return value
