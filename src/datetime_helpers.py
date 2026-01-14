import datetime
from typing import List


# Shortens the datetime system
def dt(y, m, d, h, mi=0):
    return datetime.datetime(y, m, d, h, mi)

# Provides intervals for a range of dates with the same daily interval
def daily_interval(first_y: int, first_m: int, first_d: int,
                   last_y: int, last_m: int, last_d: int,
                   intervals: List[tuple[int, int]]) -> List[tuple[datetime.datetime, datetime.datetime]]:

    result: List[tuple[datetime.datetime, datetime.datetime]] = []

    start_date: datetime.datetime = datetime.datetime(first_y, first_m, first_d)
    end_date: datetime.datetime = datetime.datetime(last_y, last_m, last_d)

    current: datetime.datetime = start_date

    while current <= end_date:
        for start_h, end_h in intervals:
            result.append((dt(current.year, current.month, current.day, start_h),
                           dt(current.year, current.month, current.day, end_h)))
        current += datetime.timedelta(days=1)
    return result

# Provides intervals for a range of dates with the same weekly interval
def weekly_interval(first_y: int, first_m: int, first_d: int,
                   last_y: int, last_m: int, last_d: int,
                   intervals: List[tuple[int, int, int]]) -> List[tuple[datetime.datetime, datetime.datetime]]:

    result: List[tuple[datetime.datetime, datetime.datetime]] = []

    start_date: datetime.datetime = datetime.datetime(first_y, first_m, first_d)
    end_date: datetime.datetime = datetime.datetime(last_y, last_m, last_d)

    current: datetime.datetime = start_date

    while current <= end_date:
        day_of_week = current.weekday()
        for day, start_h, end_h in intervals:
            if day == day_of_week:
                result.append((dt(current.year, current.month, current.day, start_h),
                               dt(current.year, current.month, current.day, end_h)))
        current += datetime.timedelta(days=1)
    return result