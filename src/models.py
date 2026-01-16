from datetime import datetime
from enum import Enum
from typing import Self

from pydantic import BaseModel, Field, model_validator


class DayOfWeek(str, Enum):
    """Days of the week enumeration."""

    MONDAY = "Monday"
    TUESDAY = "Tuesday"
    WEDNESDAY = "Wednesday"
    THURSDAY = "Thursday"
    FRIDAY = "Friday"
    SATURDAY = "Saturday"
    SUNDAY = "Sunday"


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
        """Docstring for validate_coursework_logic."""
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
            raise ValueError(
                msg,
            )

        return self


# user preference / constraints
class Config(BaseModel):
    """Docstring for Config."""
    daily_work_hours: float = Field(..., gt=0, le=24, description="Maximum number of work hours per day")
    # days that want to take a break or don't want to work on coursework
    blocked_days: list[DayOfWeek] = Field(
        default_factory=list, description="List of days when no work can be scheduled",
    )

    @model_validator(mode="after")
    def validate_config(self) -> Self:
        """Docstring for validate_config."""
        no_work_days = 7
        if len(self.blocked_days) >= no_work_days:
            msg = "All days are blocked. At least one working day is required."
            raise ValueError(msg)
        return self


class ScheduleRequest(BaseModel):
    """Docstring for ScheduleRequest."""
    courseworks: list[Coursework] = Field(..., description="List of coursework items to be scheduled")
    config: Config
