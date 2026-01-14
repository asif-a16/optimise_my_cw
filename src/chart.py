import datetime as dt
from dataclasses import dataclass
from typing import List


# At the moment this class is a placeholder because the exact format of
# a schedule has not been written yet.
@dataclass
class ScheduleItem:
    """Represents one task that can be scheduled."""
    startTime: dt.datetime
    duration: int  # number of minutes


Schedule = List[ScheduleItem]
