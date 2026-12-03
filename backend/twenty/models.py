from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Reply(BaseModel):
    answer: Literal["yes", "no", "sometimes", "unclear"]

    @field_validator("answer", mode="before")
    @classmethod
    def tidy(cls, value):
        return value.strip().strip(".!").lower() if isinstance(value, str) else value


class Hint(BaseModel):
    hint: str = Field(max_length=200)
