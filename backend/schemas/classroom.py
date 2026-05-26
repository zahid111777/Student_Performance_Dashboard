from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ClassroomCreate(BaseModel):
    name: str
    academic_year: Optional[str] = None
    grade_level: Optional[str] = None


class ClassroomUpdate(BaseModel):
    name: Optional[str] = None
    academic_year: Optional[str] = None
    grade_level: Optional[str] = None


class ClassroomResponse(BaseModel):
    id: int
    teacher_id: int
    name: str
    academic_year: Optional[str] = None
    grade_level: Optional[str] = None
    student_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True
