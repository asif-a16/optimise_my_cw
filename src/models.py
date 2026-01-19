from datetime import datetime
from enum import IntEnum
from typing import Self

from pydantic import BaseModel, Field, model_validator


class DayOfWeek(IntEnum):
    """Days of the Week, for validation."""
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6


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


def _default_availability() -> list[tuple[int, int, int]]:
    """Generates the default schedule:
    - Weekdays (0-4): 19:00 to 21:00
    - Weekends (5-6): 14:00 to 19:00.
    """  # noqa: D205
    schedule = []
    # Weekdays: Mon(0) to Fri(4)
    for day in range(5):
        schedule = [ *schedule, (day, 19, 21) ]

    # Weekends: Sat(5) to Sun(6)
    for day in range(5, 7):
        schedule = [ *schedule, (day, 14, 19) ]

    return schedule


# user preference / constraints
class Config(BaseModel):
    """User configuration.
    Enforces MUTUAL EXCLUSION between granular 'weekly_availability'
    and high-level 'preferred_minutes'.
    """  # noqa: D205

    weekly_availability: list[tuple[int, int, int]] = Field(
        default_factory=_default_availability,
        description="List of (day_index, start_hour, end_hour).",
    )

    blocked_days: list[DayOfWeek] = Field(
        default_factory=list,
        description="List of days to strictly block.",
    )
    preferred_weekday_minutes: int | None = Field(None, description="Target minutes for Mon-Fri")
    preferred_weekend_minutes: int | None = Field(None, description="Target minutes for Sat-Sun")

    @model_validator(mode="after")
    def process_config(self) -> Self:  # noqa: C901
        """Validates that user didn't mix manual availability with preferred minutes,
        then normalizes the data.
        """  # noqa: D205
        # Check which fields were explicitly provided by the user
        user_set_fields = self.model_fields_set

        has_manual_availability = "weekly_availability" in user_set_fields
        has_preferred_minutes = (
            "preferred_weekday_minutes" in user_set_fields or "preferred_weekend_minutes" in user_set_fields
        )

        # Mutually Exclusive Check
        if has_manual_availability and has_preferred_minutes:
            msg = (
                "Ambiguous Configuration: You cannot provide 'weekly_availability' "
                "AND 'preferred_minutes' at the same time. Please use one method."
            )
            raise ValueError(
                msg,
            )

        # Handle "Preferred Minutes" -> Generate Schedule
        if has_preferred_minutes:
            # Use defaults if one is missing but the other is present
            wd_mins = self.preferred_weekday_minutes if self.preferred_weekday_minutes is not None else 120
            we_mins = self.preferred_weekend_minutes if self.preferred_weekend_minutes is not None else 300
            new_schedule = []

            def make_slot(day_idx: int, minutes: int, end_hour: int) -> tuple[int, int, int] | None:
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
        if len(self.blocked_days) >= len(DayOfWeek):
            msg = "All days are blocked. At least one working day is required."
            raise ValueError(msg)

        day_hours = 24
        for day, start, end in self.weekly_availability:
            if day not in range(len(DayOfWeek)):
                msg = f"Day index must be 0-6. Found: {day}"
                raise ValueError(msg)
            if start not in range(day_hours) or end not in range(day_hours):
                msg = f"Hours must be 0-24. Found: {start}-{end}"
                raise ValueError(msg)
            if start >= end:
                msg = f"Start hour ({start}) must be before end hour ({end})."
                raise ValueError(msg)

        return self


class ScheduleRequest(BaseModel):
    """The basic input to the scheduler."""
    courseworks: list[Coursework] = Field(..., description="List of coursework items to be scheduled")
    config: Config = Field(default_factory=Config.model_construct)
    # config is optional, if no config provided, assume 2 hr weekday, 5hr weekend workload
    # but i feel kinda bad, assume people are accepting this, if not they have to give the config
    # tell what intervals they are available to work on tasks
