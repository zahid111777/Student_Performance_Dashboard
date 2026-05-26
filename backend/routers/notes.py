from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.note import NoteCreate, NoteResponse
from models.teacher_note import TeacherNote
from models.student import Student
from models.classroom import Classroom
from services.auth_service import get_current_user

router = APIRouter(tags=["Notes"])


@router.post("/notes", response_model=NoteResponse, status_code=201)
def add_note(
    data: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    student = db.query(Student).filter(Student.id == data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    classroom = db.query(Classroom).filter(
        Classroom.id == student.classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=403, detail="Not authorized")

    note = TeacherNote(
        teacher_id=current_user.id,
        student_id=data.student_id,
        content=data.content,
        note_type=data.note_type,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/notes/student/{student_id}", response_model=list[NoteResponse])
def get_notes(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    classroom = db.query(Classroom).filter(
        Classroom.id == student.classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=403, detail="Not authorized")

    notes = db.query(TeacherNote).filter(
        TeacherNote.student_id == student_id
    ).order_by(TeacherNote.created_at.desc()).all()
    return notes
