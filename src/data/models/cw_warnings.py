from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import AfterValidator, BaseModel, BeforeValidator, Field

from src.data.models import BaseCoursework

def group_dates(v: list[tuple[str, str]]) -> dict[str, list[str]]:
    """Translate the easier to write JSON list[tuple[str, str]] into a more useful dict[str, list[str]]."""
    grouped = {}
    for m1, m2 in v:
        grouped.setdefault(m1, []).append(m2)
        grouped.setdefault(m2, []).append(m1)

    return grouped



class Coursework(BaseCoursework):
    """A coursework for checking warnings, such as deadline clashes and significant overlaps."""
    weight: float = Field(..., gt=0.0, le=1.0, description="How 'important' the coursework is")

class WarningConfig(BaseModel):
    """Configuration for the warning checking."""
    xor: Annotated[dict[str, list[str]], BeforeValidator(group_dates)] = Field({}, description="List of modules that are mutually exclusive")

def sort_cws(cws: list[Coursework]) -> list[Coursework]:
    """Sort courseworks by end date."""
    cws.sort(key = lambda x: x.end)
    return cws

class WarningRequest(BaseModel):
    """A request for warning checking on courseworks."""
    courseworks: Annotated[list[Coursework], AfterValidator(sort_cws)] = Field(..., description="List of courseworks to check through")
    config: WarningConfig = Field(default_factory=WarningConfig, description="Configuration for the checking") # pyright: ignore [reportArgumentType]

class WarningType(Enum):
    """Type of the Warning."""
    DeadlineClash = 0
    Overlap = 1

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
