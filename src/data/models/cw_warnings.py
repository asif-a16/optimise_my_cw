from datetime import datetime
from typing import Self
from pydantic import BaseModel, Field, field_validator

from src.data.models import BaseCoursework

class Coursework(BaseCoursework):
    """A coursework for checking warnings, such as deadline clashes and significant overlaps."""
    weight: float = Field(..., gt=0.0, le=1.0, description="How 'important' the coursework is")

class WarningConfig(BaseModel):
    """Configuration for the warning checking."""
    xor: dict[str, list[str]] = Field({}, description="List of modules that are mutually exclusive")

    @field_validator("xor", mode="before")
    @classmethod
    def transform_data(cls, v: list[tuple[str, str]]) -> dict[str, list[str]]:
        """Translate the easier to write JSON list[tuple[str, str]] into a more useful dict[str, list[str]]."""
        new_dict = {}
        for k, val in v:
            new_dict.setdefault(k, []).append(val)
        return new_dict

class WarningRequest(BaseModel):
    """A request for warning checking on courseworks."""
    courseworks: list[Coursework] = Field(..., description="List of courseworks to check through")
    config: WarningConfig = Field(default_factory=WarningConfig, description="Configuration for the checking") # pyright: ignore [reportArgumentType]

class WarningType():
    """Type of the Warning."""
    ...

class CourseworkWarning(BaseModel):
    """A warning from coursework checking.

    This represents that a issue might have been found.
    """
    name: str = Field(..., description="The name of the coursework", frozen=True)
    module: str = Field(..., description="The module associated with the coursework", frozen=True)
    date: datetime = Field(..., description="The date of the issue", frozen=True)
    warning_type: WarningType
    weight: float = Field(..., gt=0.0, le=1.0, description="How critical the issue is", frozen=True)

class WarningsResult(BaseModel):
    """The return result."""
    warnings: list[CourseworkWarning]
