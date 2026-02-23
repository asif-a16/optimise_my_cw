from enum import StrEnum
from typing import Any, Self

from pydantic import BaseModel, Field, model_validator

from src.data.models.base import BaseCoursework
from src.util.datetime_helpers import DayOfWeek, WeeklyInterval


def _is_valid_interval(entry: object) -> bool:
    """Return True if entry is a non-null interval that can be parsed as a WeeklyInterval."""
    return not (entry is None or (isinstance(entry, (list, tuple)) and all(v is None for v in entry)))


class WorkloadLevel(StrEnum):
    """Enum representing different levels of daily workload intensity."""

    LOW = "low"  # 2hr per day
    MEDIUM = "medium"  # 4hr per day
    HIGH = "high"  # 6hr per day


class SchedulingStrategy(StrEnum):
    """Strategies for allocating coursework to time slots."""

    EDF = "edf"          # Earliest Deadline First
    MINMAX = "minmax"    # Minimize maximum daily workload
    LATE = "procrastination" # Procrastinate everything


class Coursework(BaseCoursework):
    """Docstring for Coursework."""

    expected_time: int = Field(..., gt=0, description="Expected time to complete in MINUTES")

    # hard constraint validation
    @model_validator(mode="after")
    def validate_feasability(self) -> Self:
        """Validate coursework constraints.

        Ensures that:
        - End date is after start date
        - Expected time is positive

        Returns:
            Self: The validated coursework instance

        Raises:
            ValueError: If validation constraints are violated
        """
        available_window = (self.end - self.start).total_seconds() / 60
        if self.expected_time > available_window:
            msg = (
                f"Coursework '{self.name}' impossible: "
                f"Needs {self.expected_time} minutes, but window is only {available_window:.2f} minutes."
            )
            raise ValueError(msg)

        return self


def _default_availability() -> list[WeeklyInterval]:
    """Generates the default schedule:
    - Weekdays (0-4): 19:00 to 21:00
    - Weekends (5-6): 14:00 to 19:00.
    """  # noqa: D205
    # Weekdays: Mon(0) to Fri(4)
    weekdays = [WeeklyInterval(DayOfWeek(day), 19, 21) for day in range(DayOfWeek.MONDAY, DayOfWeek.SATURDAY)]

    # Weekends: Sat(5) to Sun(6)
    weekends = [WeeklyInterval(DayOfWeek(day), 14, 19) for day in [DayOfWeek.SATURDAY, DayOfWeek.SUNDAY]]

    return weekdays + weekends


# user preference / constraints
class Config(BaseModel):
    """User configuration.
    Enforces MUTUAL EXCLUSION between granular 'weekly_availability'
    and high-level 'preferred_minutes'.
    """  # noqa: D205

    strategy: SchedulingStrategy = Field(
        default=SchedulingStrategy.EDF,
        description="Scheduling algorithm: 'edf' or 'minmax'.",
    )

    weekly_availability: list[WeeklyInterval] = Field(
        default_factory=_default_availability,
        description="List of WeeklyInterval(day_of_week, start_hour, end_hour).",
    )

    blocked_days: list[DayOfWeek] = Field(
        default_factory=list,
        description="List of days to strictly block.",
    )
    preferred_weekday_minutes: int | None = Field(None, description="Target minutes for Mon-Fri")
    preferred_weekend_minutes: int | None = Field(None, description="Target minutes for Sat-Sun")
    workload_level: WorkloadLevel | None = Field(None, description="workload level preference")
    buffer: int = Field(
        default=0,
        ge=0,
        description="Number of days to move the deadlines up by for a safety margin.",
    )

    @model_validator(mode="before")
    @classmethod
    def expand_workload(cls, data: Any) -> Any:  # noqa: ANN401
        """Check if workload_level is chosen before validation.
        If so, set preferred_weekday_minutes and preferred_weekend_minutes accordingly.
        Also filters null entries from weekly_availability and treats 0-minute
        preferred_*_minutes values as unset (equivalent to omitting the field).
        """  # noqa: D205
        if isinstance(data, dict):
            # Filter null/None entries from weekly_availability.
            # Removes entries that are None or lists/tuples where all values are None
            # (e.g. the [[null, null, null]] placeholder from the API example docs).
            if "weekly_availability" in data and isinstance(data["weekly_availability"], list):
                data["weekly_availability"] = [
                    entry for entry in data["weekly_availability"] if _is_valid_interval(entry)
                ]
                if not data["weekly_availability"]:
                    del data["weekly_availability"]

            # Treat 0 as equivalent to omitting preferred_*_minutes
            for field in ("preferred_weekday_minutes", "preferred_weekend_minutes"):
                if data.get(field) == 0:
                    del data[field]

        if isinstance(data, dict) and data.get("workload_level"):
            level = data.get("workload_level")

            if level == "low":
                # Low: Weekday 2h (120m), Weekend 2h (120m)
                data.setdefault("preferred_weekday_minutes", 120)
                data.setdefault("preferred_weekend_minutes", 120)

            elif level == "medium":
                # Medium: Weekday 4h (240m), Weekend 5h (300m)
                data.setdefault("preferred_weekday_minutes", 240)
                data.setdefault("preferred_weekend_minutes", 300)

            elif level == "high":
                # High: Weekday 6h (360m), Weekend 8h (480m)
                data.setdefault("preferred_weekday_minutes", 360)
                data.setdefault("preferred_weekend_minutes", 480)

        return data

    @model_validator(mode="after")
    def process_config(self) -> Self:  # noqa: C901, PLR0912
        """Validates that user didn't mix manual availability with preferred minutes,
        then normalizes the data.
        """  # noqa: D205
        # Check which fields were explicitly provided by the user
        user_set_fields = self.model_fields_set

        has_manual_availability = "weekly_availability" in user_set_fields
        has_preferred_minutes = (
            ("preferred_weekday_minutes" in user_set_fields and self.preferred_weekday_minutes)
            or ("preferred_weekend_minutes" in user_set_fields and self.preferred_weekend_minutes)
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

            def make_slot(day_idx: DayOfWeek, minutes: int, end_hour: int) -> WeeklyInterval | None:
                if minutes <= 0:
                    return None
                hours_needed = minutes / 60
                start_hour = max(0, int(end_hour - hours_needed))
                return WeeklyInterval(day_idx, start_hour, end_hour)

            # Weekdays (End at 22:00)
            for d in range(DayOfWeek.MONDAY, DayOfWeek.SATURDAY):
                if d not in self.blocked_days:
                    slot = make_slot(DayOfWeek(d), wd_mins, end_hour=22)
                    if slot:
                        new_schedule.append(slot)
            # Weekends (End at 19:00)
            for d in range(DayOfWeek.SATURDAY, DayOfWeek.SUNDAY + 1):
                if d not in self.blocked_days:
                    slot = make_slot(DayOfWeek(d), we_mins, end_hour=19)
                    if slot:
                        new_schedule.append(slot)

            self.weekly_availability = new_schedule

        # Validation checks (Blocked days & Time logic)
        if len(self.blocked_days) >= len(DayOfWeek):
            msg = "All days are blocked. At least one working day is required."
            raise ValueError(msg)

        day_hours = 24
        for interval in self.weekly_availability:
            if interval.day_of_week not in range(len(DayOfWeek)):
                msg = f"Day index must be 0-6. Found: {interval.day_of_week}"
                raise ValueError(msg)
            if interval.start_hour not in range(day_hours) or interval.end_hour not in range(day_hours):
                msg = f"Hours must be 0-24. Found: {interval.start_hour}-{interval.end_hour}"
                raise ValueError(msg)
            if interval.start_hour >= interval.end_hour:
                msg = f"Start hour ({interval.start_hour}) must be before end hour ({interval.end_hour})."
                raise ValueError(msg)

        return self


class ScheduleRequest(BaseModel):
    """The basic input to the scheduler."""

    courseworks: list[Coursework] = Field(..., description="List of coursework items to be scheduled")
    config: Config = Field(default_factory=Config.model_construct)
    # config is optional, if no config provided, assume 2 hr weekday, 5hr weekend workload
    # but i feel kinda bad, assume people are accepting this, if not they have to give the config
    # tell what intervals they are available to work on tasks


class Module(BaseModel):
    """Represents an academic module containing courseworks.

    Attributes:
        name: Module name (e.g., "Deep Learning")
        courseworks: List of courseworks belonging to this module
    """

    name: str = Field(..., description="Module name, e.g.deep learning ")
    courseworks: list[Coursework] = Field(default_factory=list, description="List of courseworks for this module")
    module_code: str | None = Field(None, description="The module code associated with the coursework")

    def add_coursework(self, cw: Coursework) -> None:
        """Add a coursework to this module.

        Args:
            cw: The coursework to add

        Raises:
            ValueError: If the coursework's module name doesn't match this module
        """
        # make sure coursework belongs to this module
        if cw.module != self.name:
            msg = f"Coursework module '{cw.module}' does not match Module '{self.name}'"
            raise ValueError(msg)
        self.courseworks.append(cw)
