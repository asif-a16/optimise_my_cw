from datetime import UTC, datetime
from typing import Self
from pydantic import Field, field_validator, model_validator

from src.data.models import BaseCoursework
from src.util.datetime_helpers import normalise_datetime

class Coursework(BaseCoursework):
    """A coursework for checking warnings, such as deadline clashes and significant overlaps."""
    weight: float = Field(..., gt=0.0, le=1.0, description="How 'important' the coursework is")
