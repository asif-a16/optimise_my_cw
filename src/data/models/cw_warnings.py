from typing import Self
from pydantic import BaseModel, Field

from src.data.models import BaseCoursework

class Coursework(BaseCoursework):
    """A coursework for checking warnings, such as deadline clashes and significant overlaps."""
    weight: float = Field(..., gt=0.0, le=1.0, description="How 'important' the coursework is")

class WarningConfig(BaseModel):
    xor: list[str] = Field([], description="List of modules that are mutually exclusive")

class WarningRequest(BaseModel):
    courseworks: list[Coursework] = Field(..., description="List of courseworks to check through")
    config: WarningConfig = Field(default_factory=WarningConfig, description="Configuration for the checking") # pyright: ignore [reportArgumentType]
