from datetime import datetime
<<<<<<< HEAD
from enum import IntEnum
from typing import Self, List, Tuple, Optional

class DayOfWeek(IntEnum):
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6
=======
from enum import Enum
from typing import Self

from pydantic import BaseModel, Field, model_validator


class DayOfWeek(str, Enum):
    """Days of the week."""
    MONDAY = "Monday"
    TUESDAY = "Tuesday"
    WEDNESDAY = "Wednesday"
    THURSDAY = "Thursday"
    FRIDAY = "Friday"
    SATURDAY = "Saturday"
    SUNDAY = "Sunday"


>>>>>>> master
class Coursework(BaseModel):
    """Docstring for Coursework."""

    name: str = Field(..., description="The name of the coursework")
    module: str = Field(..., description="The module associated with the coursework")
    start: datetime
    end: datetime
    expected_time: int = Field(..., gt=0, description="Expected time to complete in MINUTES")
    # hard constraint validation
    @model_validator(mode="after")
    # mode == "after" means the validation runs after BaseModel validations and parsing
    def validate_coursework_logic(self) -> Self:
        """INSERT DOCSTRING HERE."""
        # 1. check date logic
        if self.end <= self.start:
            msg = "End date must be after start date"
            raise ValueError(msg)

        # 2. check feasibility
        available_window = (self.end - self.start).total_seconds() / 60
        if self.expected_time > available_window:
            msg = (
                f"Coursework '{self.name}' impossible: "
                f"Needs {self.expected_time}h, but window is only {available_window:.2f}h."
            )
            raise ValueError(msg)

        return self

def _default_availability() -> List[Tuple[int, int, int]]:
    """
    Generates the default schedule:
    - Weekdays (0-4): 19:00 to 21:00
    - Weekends (5-6): 14:00 to 19:00
    """
    schedule = []
    # Weekdays: Mon(0) to Fri(4)
    for day in range(5):
        schedule.append((day, 19, 21))

    # Weekends: Sat(5) to Sun(6)
    for day in range(5, 7):
        schedule.append((day, 14, 19))

    return schedule

# user preference / constraints
class Config(BaseModel):
    """
    User configuration.
    Enforces MUTUAL EXCLUSION between granular 'weekly_availability'
    and high-level 'preferred_minutes'.
    """

    weekly_availability: List[Tuple[int, int, int]] = Field(
        default_factory=_default_availability,
        description="List of (day_index, start_hour, end_hour)."
    )

    blocked_days: List[DayOfWeek] = Field(
        default_factory=list,
        description="List of days to strictly block."
    )
    preferred_weekday_minutes: Optional[int] = Field(None, description="Target minutes for Mon-Fri")
    preferred_weekend_minutes: Optional[int] = Field(None, description="Target minutes for Sat-Sun")

    @model_validator(mode="after")
    def resolve_and_validate_config(self) -> Self:
        """
        Validates that user didn't mix manual availability with preferred minutes,
        then normalizes the data.
        """
        # Check which fields were explicitly provided by the user
        user_set_fields = self.model_fields_set

        has_manual_availability = "weekly_availability" in user_set_fields
        has_preferred_minutes = (
            "preferred_weekday_minutes" in user_set_fields or
            "preferred_weekend_minutes" in user_set_fields
        )

        # Mutually Exclusive Check
        if has_manual_availability and has_preferred_minutes:
            raise ValueError(
                "Ambiguous Configuration: You cannot provide 'weekly_availability' "
                "AND 'preferred_minutes' at the same time. Please use one method."
            )

        # Handle "Preferred Minutes" -> Generate Schedule
        if has_preferred_minutes:
            # Use defaults if one is missing but the other is present
            wd_mins = self.preferred_weekday_minutes if self.preferred_weekday_minutes is not None else 120
            we_mins = self.preferred_weekend_minutes if self.preferred_weekend_minutes is not None else 300
            new_schedule = []
            def make_slot(day_idx, minutes, end_hour):
                if minutes <= 0:
                    return None
                hours_needed = minutes / 60
                start_hour = max(0, int(end_hour - hours_needed))
                return (day_idx, start_hour, end_hour)
            # Weekdays (End at 22:00)
            for d in range(5):
                slot = make_slot(d, wd_mins, end_hour=22)
                if slot:
                    new_schedule.append(slot)
            # Weekends (End at 19:00)
            for d in range(5, 7):
                slot = make_slot(d, we_mins, end_hour=19)
                if slot:
                    new_schedule.append(slot)

            self.weekly_availability = new_schedule

        # Validation checks (Blocked days & Time logic)
        if len(self.blocked_days) >= 7:
            raise ValueError("All days are blocked. At least one working day is required.")

        for day, start, end in self.weekly_availability:
            if not (0 <= day <= 6):
                raise ValueError(f"Day index must be 0-6. Found: {day}")
            if not (0 <= start < 24) or not (0 <= end <= 24):
                raise ValueError(f"Hours must be 0-24. Found: {start}-{end}")
            if start >= end:
                raise ValueError(f"Start hour ({start}) must be before end hour ({end}).")

        return self

class ScheduleRequest(BaseModel):
<<<<<<< HEAD
    courseworks: list[Coursework] = Field(..., description="List of coursework items to be scheduled")
    config: Config = Field(default_factory=Config)
    #config is optional, if no config provided, assume 2 hr weekday, 5hr weekend workload
    # but i feel kinda bad, assume people are accepting this, if not they have to give the config
    # tell what intervals they are available to work on tasks

=======
    """INSERTDOCSTRIN."""
    courseworks: list[Coursework] = Field(..., description="List of coursework items to be scheduled")
    config: Config
>>>>>>> master
