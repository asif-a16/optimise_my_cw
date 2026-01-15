import datetime
from typing import List

def dt(y, m, d, h, mi=0):
    """Shortens the datetime system"""
    return datetime.datetime(y, m, d, h, mi)

def daily_interval(first_y: int, first_m: int, first_d: int,
                   last_y: int, last_m: int, last_d: int,
                   intervals: List[tuple[int, int]]) -> List[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same daily interval (start date and end date inclusive)"""

    result: List[tuple[datetime.datetime, datetime.datetime]] = []

    start_date: datetime.datetime = datetime.datetime(first_y, first_m, first_d)
    end_date: datetime.datetime = datetime.datetime(last_y, last_m, last_d)

    current: datetime.datetime = start_date

    # Adds the inputted interval every day of the week
    while current <= end_date:
        for start_h, end_h in intervals:
            result.append((dt(current.year, current.month, current.day, start_h),
                           dt(current.year, current.month, current.day, end_h)))
        # Increments the day
        current += datetime.timedelta(days=1)
    return result

def weekly_interval(first_y: int, first_m: int, first_d: int,
                   last_y: int, last_m: int, last_d: int,
                   intervals: List[tuple[int, int, int]]) -> List[tuple[datetime.datetime, datetime.datetime]]:
    """Provides intervals for a range of dates with the same weekly interval (start date and end date inclusive)"""

    result: List[tuple[datetime.datetime, datetime.datetime]] = []

    start_date: datetime.datetime = datetime.datetime(first_y, first_m, first_d)
    end_date: datetime.datetime = datetime.datetime(last_y, last_m, last_d)

    current: datetime.datetime = start_date

    # Loops through all the days, adding intervals according to the day of the week
    while current <= end_date:
        day_of_week = current.weekday()
        for day, start_h, end_h in intervals:
            if day == day_of_week:
                result.append((dt(current.year, current.month, current.day, start_h),
                               dt(current.year, current.month, current.day, end_h)))
        # Increments the day
        current += datetime.timedelta(days=1)
    return result