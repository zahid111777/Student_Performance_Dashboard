from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import date, datetime


class GradeCreate(BaseModel):
    student_id: int
    subject_id: int
    assessment_name: str
    assessment_type: str  # quiz|assignment|midterm|final|project
    marks_obtained: float
    max_marks: float
    grade_date: Optional[date] = None

    @field_validator("marks_obtained")
    @classmethod
    def marks_not_negative(cls, v):
        if v < 0:
            raise ValueError("Marks cannot be negative")
        return v

    @field_validator("max_marks")
    @classmethod
    def max_marks_positive(cls, v):
        if v <= 0:
            raise ValueError("Max marks must be positive")
        return v


class GradeUpdate(BaseModel):
    assessment_name: Optional[str] = None
    assessment_type: Optional[str] = None
    marks_obtained: Optional[float] = None
    max_marks: Optional[float] = None
    grade_date: Optional[date] = None

    @field_validator("marks_obtained")
    @classmethod
    def marks_not_negative(cls, v):
        if v is not None and v < 0:
            raise ValueError("Marks cannot be negative")
        return v


class GradeResponse(BaseModel):
    id: int
    student_id: int
    subject_id: int
    assessment_name: str
    assessment_type: str
    marks_obtained: float
    max_marks: float
    percentage: float
    grade_date: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CSVImportResponse(BaseModel):
    rows_imported: int
    warnings: list[str] = []
    errors: list[str] = []
