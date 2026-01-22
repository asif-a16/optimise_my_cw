import datetime

# Maybe in the future this could be turned into a very thin wrapper rather than a type alias
DateTriple = tuple[int, int, int]


def daily_interval(
    first: DateTriple,
    last: DateTriple,
    intervals: list[tuple[int, int]],
) -> list[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same daily interval."""
    result: list[tuple[datetime.datetime, datetime.datetime]] = []
    first_y, first_m, first_d = first
    last_y, last_m, last_d = last

    start_date: datetime.datetime = datetime.datetime(first_y, first_m, first_d)  # noqa: DTZ001
    end_date: datetime.datetime = datetime.datetime(last_y, last_m, last_d)  # noqa: DTZ001

    current: datetime.datetime = start_date

    while current <= end_date:
        for start_h, end_h in intervals:
            result.append(
                (
                    datetime.datetime(current.year, current.month, current.day, start_h),  # noqa: DTZ001
                    datetime.datetime(current.year, current.month, current.day, end_h),  # noqa: DTZ001
                ),
            )
        current += datetime.timedelta(days=1)
    return result


def weekly_interval(
    first: DateTriple,
    last: DateTriple,
    intervals: list[tuple[int, int, int]],
) -> list[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same weekly interval."""
    result: list[tuple[datetime.datetime, datetime.datetime]] = []
    first_y, first_m, first_d = first
    last_y, last_m, last_d = last

    start_date: datetime.datetime = datetime.datetime(first_y, first_m, first_d)  # noqa: DTZ001
    end_date: datetime.datetime = datetime.datetime(last_y, last_m, last_d)  # noqa: DTZ001

    current: datetime.datetime = start_date

    while current <= end_date:
        day_of_week = current.weekday()
        for day, start_h, end_h in intervals:
            if day == day_of_week:
                result.append(
                    (
                        datetime.datetime(current.year, current.month, current.day, start_h),  # noqa: DTZ001
                        datetime.datetime(current.year, current.month, current.day, end_h),  # noqa: DTZ001
                    ),
                )
        current += datetime.timedelta(days=1)
    return result
