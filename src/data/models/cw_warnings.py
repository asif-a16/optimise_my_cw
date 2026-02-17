from typing import Annotated

from pydantic import AfterValidator, BaseModel, BeforeValidator, Field

from src.data.models.base import BaseCoursework


class Validators:
    """Helpers for validators."""

    @staticmethod
    def sort_cws[B: BaseCoursework](cws: list[B]) -> list[B]:
        """Sort courseworks by end date."""
        cws.sort(key=lambda x: x.end)
        return cws

    @staticmethod
    def group_dates(v: list[tuple[str, str]]) -> dict[str, list[str]]:
        """Translate the easier to write JSON list[tuple[str, str]] into a more useful dict[str, list[str]]."""
        grouped = {}
        for m1, m2 in v:
            grouped.setdefault(m1, []).append(m2)
            grouped.setdefault(m2, []).append(m1)

        return grouped


class DeadlineConflictCw(BaseCoursework):
    """A coursework for checking warnings, such as deadline clashes and significant overlaps."""

    weight: float = Field(..., gt=0.0, le=1.0, description="How 'important' the coursework is")


class DeadlineConflictConfig(BaseModel):
    """Configuration for the warning checking."""

    xor: Annotated[dict[str, frozenset[str]], BeforeValidator(Validators.group_dates)] = Field(
        {},
        description="List of modules that are mutually exclusive",
    )


class DeadlineConflictRequest(BaseModel):
    """The request made to the API, containing all the information required."""

    courseworks: Annotated[list[DeadlineConflictCw], AfterValidator(Validators.sort_cws)] = Field(
        ...,
        description="List of courseworks to check through",
    )
    config: DeadlineConflictConfig = Field(
        default_factory=DeadlineConflictConfig,
        description="Configuration for the checking",
    )  # pyright: ignore [reportArgumentType]


class DeadlineConflictWarning(BaseModel):
    """A warning from coursework checking.

    This represents that a issue might have been found.
    """

    cws: list[DeadlineConflictCw] = Field(..., description="List of courseworks causing an issue", frozen=True)
    weight: float = Field(..., gt=0.0, le=1.0, description="How critical the issue is", frozen=True)


class DeadlineConflictResult(BaseModel):
    """The return result."""

    warnings: list[DeadlineConflictWarning]


class OverlapConflictCw(BaseCoursework):
    """A coursework for checking warnings, such as deadline clashes and significant overlaps."""

    weight: float = Field(..., gt=0.0, le=1.0, description="How 'important' the coursework is")
    expected_time: int = Field(default=0, gt=0, description="Expected time to complete in MINUTES")


class OverlapConflictWarning(BaseModel):
    """A warning from coursework checking.

    This represents that an issue has been found.
    """

    cws: list[OverlapConflictCw] = Field(..., description="List of courseworks causing an issue", frozen=True)
    weight: float = Field(..., gt=0.0, le=1.0, description="How critical the issue is", frozen=True)


class OverlapConflictConfig(BaseModel):
    """Configuration for the warning checking."""

    xor: Annotated[dict[str, frozenset[str]], BeforeValidator(Validators.group_dates)] = Field(
        default={},
        description="List of modules that are mutually exclusive",
    )
    conc_mods: int = Field(
        default=5,
        gt=1,
        description="Maximum number of modules that may be taken concurrently by one student",
    )
    max_daily_work: int = Field(
        default=120,
        gt=0,
        description="Maximum number of minutes that a student is *forced* to work per day",
    )


class OverlapConflictResult(BaseModel):
    """The return result."""

    warnings: list[OverlapConflictWarning]


class OverlapConflictRequest(BaseModel):
    """The request made to the API, containing all the information required."""

    courseworks: Annotated[list[OverlapConflictCw], AfterValidator(Validators.sort_cws)] = Field(
        ...,
        description="List of courseworks to check through",
    )
    config: OverlapConflictConfig = Field(
        default_factory=OverlapConflictConfig,
        description="Configuration for the checking",
    )
