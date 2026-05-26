from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class StudentCreate(BaseModel):
    student_name: str
    roll_number: Optional[str] = None
    gender: Optional[str] = None
    attendance_percentage: Optional[float] = None
    notes: Optional[str] = None


class StudentUpdate(BaseModel):
    student_name: Optional[str] = None
    roll_number: Optional[str] = None
    gender: Optional[str] = None
    attendance_percentage: Optional[float] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class StudentResponse(BaseModel):
    id: int
    classroom_id: int
    student_name: str
    roll_number: Optional[str] = None
    gender: Optional[str] = None
    attendance_percentage: Optional[float] = None
    notes: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
