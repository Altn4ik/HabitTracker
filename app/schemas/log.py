from pydantic import BaseModel
from datetime import date


class HabitLogCreate(BaseModel):
    date: date
    is_completed: bool