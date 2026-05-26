from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SubjectCreate(BaseModel):
    name: str
    max_marks: float = 100.0
    weight: float = 1.0


class SubjectResponse(BaseModel):
    id: int
    classroom_id: int
    name: str
    max_marks: float
    weight: float
    created_at: datetime

    class Config:
        from_attributes = True
