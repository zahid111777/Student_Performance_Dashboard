from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class NoteCreate(BaseModel):
    student_id: int
    content: str
    note_type: str = "observation"  # observation|intervention|parent_contact|positive


class NoteResponse(BaseModel):
    id: int
    teacher_id: int
    student_id: int
    content: str
    note_type: str
    created_at: datetime

    class Config:
        from_attributes = True
