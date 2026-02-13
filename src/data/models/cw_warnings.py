from datetime import UTC, datetime
from typing import Self
from pydantic import BaseModel, Field, field_validator, model_validator

from src.util.datetime_helpers import normalise_datetime

class Coursework(BaseModel):
    """A coursework for checking warnings, such as deadline clashes and significant overlaps."""
    name: str = Field(..., description="The name of the coursework", frozen=True)
    module: str = Field(..., description="The module associated with the coursework", frozen=True)
    start: datetime = Field(..., description="The starting date of the coursework", frozen=True)
    end: datetime = Field(..., description="The ending date of the coursework", frozen=True)
    weight: float = Field(..., gt=0.0, le=1.0, description="How 'important' the coursework is")

    @field_validator("start", "end", mode="after")
    @classmethod
    def normalize_datetime_to_aware(cls, value: datetime) -> datetime:
        """Normalize naive datetime objects to UTC.

        If the datetime is naive (no timezone info), add UTC timezone.
        If it's already aware, return as-is.

        Args:
            value: The datetime to normalize

        Returns:
            A timezone-aware datetime in its original timezone (or UTC if naive)
        """
        return normalise_datetime(value)

    @model_validator(mode="after")
    def validate_coursework_logic(self) -> Self:
        """Validate coursework constraints.

        Ensures that:
        - End date is after start date

        Returns:
            Self: The validated coursework instance

        Raises:
            ValueError: If validation constraints are violated
        """
        if self.end <= self.start:
            msg = "End date must be after start date"
            raise ValueError(msg)

        return self
