import datetime


def daily_interval(
    first_y: int,
    first_m: int,
    first_d: int,  # noqa: PLR0913
    last_y: int,
    last_m: int,
    last_d: int,
    intervals: list[tuple[int, int]],
) -> list[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same daily interval."""
    result: list[tuple[datetime.datetime, datetime.datetime]] = []

    start_date: datetime.datetime = datetime.datetime(first_y, first_m, first_d)  # noqa: DTZ001
    end_date: datetime.datetime = datetime.datetime(last_y, last_m, last_d)  # noqa: DTZ001

    current: datetime.datetime = start_date

    while current <= end_date:
        for start_h, end_h in intervals:
            result.append(
                (
                    datetime.datetime(current.year, current.month, current.day, start_h),  # noqa: DTZ001
                    datetime.datetime(current.year, current.month, current.day, end_h),
                )
            )  # noqa: DTZ001
        current += datetime.timedelta(days=1)
    return result


def weekly_interval(
    first_y: int,
    first_m: int,
    first_d: int,  # noqa: PLR0913
    last_y: int,
    last_m: int,
    last_d: int,
    intervals: list[tuple[int, int, int]],
) -> list[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same weekly interval."""
    result: list[tuple[datetime.datetime, datetime.datetime]] = []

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
                        datetime.datetime(current.year, current.month, current.day, end_h),
                    )
                )  # noqa: DTZ001
        current += datetime.timedelta(days=1)
    return result
