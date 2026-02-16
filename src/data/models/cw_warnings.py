from enum import Enum
from typing import Annotated

from pydantic import AfterValidator, BaseModel, BeforeValidator, Field

from src.data.models.base import BaseCoursework


class Validators:
    """Helpers for validators."""
    @staticmethod
    def sort_cws[B: BaseCoursework](cws: list[B]) -> list[B]:
        """Sort courseworks by end date."""
        cws.sort(key = lambda x: x.end)
        return cws

    @staticmethod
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
    xor: Annotated[dict[str, frozenset[str]], BeforeValidator(Validators.group_dates)] \
        = Field({}, description="List of modules that are mutually exclusive")

class WarningRequest(BaseModel):
    """The request made to the API, containing all the information required."""
    courseworks: Annotated[list[Coursework], AfterValidator(Validators.sort_cws)] \
        = Field(..., description="List of courseworks to check through")
    config: WarningConfig = Field(default_factory=WarningConfig, description="Configuration for the checking") # pyright: ignore [reportArgumentType]


class WarningType(Enum):
    """Type of the Warning."""
    DeadlineClash = 0
    Overlap = 1

class CourseworkWarning(BaseModel):
    """A warning from coursework checking.

    This represents that a issue might have been found.
    """
    cws: list[Coursework] = Field(..., description="List of courseworks causing an issue", frozen=True)
    warning_type: WarningType
    weight: float = Field(..., gt=0.0, le=1.0, description="How critical the issue is", frozen=True)

class WarningsResult(BaseModel):
    """The return result."""
    warnings: list[CourseworkWarning]
