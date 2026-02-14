"""Core models."""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.functional_validators import field_validator

from src.util.datetime_helpers import normalise_datetime


class BaseCoursework(BaseModel):
    """Base coursework, containing the required shared fields."""
    name: str = Field(..., description="The name of the coursework", frozen=True)
    module: str = Field(..., description="The module associated with the coursework", frozen=True)
    start: datetime = Field(..., description="The starting date of the coursework", frozen=True)
    end: datetime = Field(..., description="The ending date of the coursework", frozen=True)

    model_config = ConfigDict(frozen=True)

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
