from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class FeedbackRow(BaseModel):
    external_id: str = Field(min_length=1)
    submitted_on: date
    channel: Literal["web", "email", "phone"]
    rating: int | None = Field(default=None, ge=1, le=5)
    comment: str = Field(min_length=1)
