from pydantic import BaseModel, Field
from typing import Optional


class HabitCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    frequency: str = Field("daily", pattern="^(daily|weekly)$")


class HabitUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    frequency: Optional[str] = Field(None, pattern="^(daily|weekly)$")
    status: Optional[str] = Field(None, pattern="^(active|paused|archived)$")