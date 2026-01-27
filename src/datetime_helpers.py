import datetime


def daily_interval(
    first: datetime.datetime,
    last: datetime.datetime,
    intervals: list[tuple[int, int]],
) -> list[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same daily interval."""
    result: list[tuple[datetime.datetime, datetime.datetime]] = []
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
    intervals: list[tuple[int, int, int]],
) -> list[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same weekly interval."""
    result: list[tuple[datetime.datetime, datetime.datetime]] = []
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
