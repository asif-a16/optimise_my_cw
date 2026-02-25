import datetime
from collections import defaultdict
from collections.abc import Sequence
from enum import IntEnum
from typing import Any, Generator, NamedTuple, Self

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

def normalise_datetime(dt: datetime.datetime) -> datetime.datetime:
    """Normalize naive datetime objects to UTC.

    If the datetime is naive (no timezone info), add UTC timezone.
    If it's already aware, return as-is.

    Args:
        dt: The datetime to normalize

    Returns:
        A timezone-aware datetime in its original timezone (or UTC if naive)
    """
    # If a date doesn't have a timezone, just assume its UTC - it doesn't really matter
    # as long as its consistent, and in other places where timezones matching matters that is
    # checked explicitly.
    return dt if dt.tzinfo else dt.replace(tzinfo=datetime.UTC)

def _extract_date_range(
    first: datetime.datetime,
    last: datetime.datetime,
) -> tuple[datetime.date, datetime.date, datetime.tzinfo | None]:
    """Extract date range and tzinfo from datetime boundaries."""
    # Theoretically we could try and normalise datetimes across timezones, or normalise both to UTC.
    # But this can get messy very quickly, and datetimes would have to get returned to their
    # original time zones. Its much easier to just say they both have to be the same and move on.
    if first.tzinfo != last.tzinfo:
        msg = "Start and end datetimes must share the same tzinfo"
        raise ValueError(msg)
    return first.date(), last.date(), first.tzinfo

def _generate_daily_steps(
    first: datetime.datetime,
    last: datetime.datetime,
) ->  Generator[tuple[datetime.date, datetime.tzinfo | None]]:
    """Shared logic for stepping through a date range."""
    start, end, tz = _extract_date_range(first, last)

    current_date = start
    while current_date <= end:
        yield current_date, tz
        current_date += datetime.timedelta(days=1)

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
        for current_date, tz in _generate_daily_steps(first, last):
            for interval in intervals:
                result.append(_create_datetime_interval(current_date, interval.start_hour, interval.end_hour, tz))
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

        by_day = defaultdict(list)
        for i in intervals:
            by_day[i.day_of_week].append(i)

        for current_date, tz in _generate_daily_steps(first, last):
            # Only loop through intervals relevant to today
            for interval in by_day[current_date.weekday()]:
                result.append(_create_datetime_interval(current_date, interval.start_hour, interval.end_hour, tz))
        return result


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

            # For some reason linters complain without the int here.
            available = int((end - start).total_seconds() // 60)
            take = min(available, daily_limit_minutes - used)

            if take > 0:
                result.append(
                    (start, start + datetime.timedelta(minutes=take)),
                )
                used += take

    return result
