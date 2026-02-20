from datetime import datetime
from typing import Annotated, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from src.util.datetime_helpers import normalise_datetime

# This file is for any "base models" that might get reused across
# different actual models, but never really used just themselves


class BaseCoursework(BaseModel):
    """Base coursework, containing the required shared fields."""

    name: str = Field(..., description="The name of the coursework", frozen=True)
    module: str = Field(..., description="The module associated with the coursework", frozen=True)
    start: Annotated[datetime, AfterValidator(normalise_datetime)] = Field(
        ...,
        description="The starting date of the coursework",
        frozen=True,
    )
    end: Annotated[datetime, AfterValidator(normalise_datetime)] = Field(
        ...,
        description="The ending date of the coursework",
        frozen=True,
    )

    model_config = ConfigDict(frozen=True)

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
