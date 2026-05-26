from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.classroom import Classroom
from models.student import Student
from models.subject import Subject
from schemas.student import StudentCreate, StudentUpdate, StudentResponse
from schemas.subject import SubjectCreate, SubjectResponse
from services.auth_service import get_current_user

router = APIRouter(prefix="/classrooms", tags=["Students & Subjects"])


def _verify_classroom(db: Session, classroom_id: int, user_id: int) -> Classroom:
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == user_id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    return classroom


@router.post("/{classroom_id}/students", response_model=StudentResponse, status_code=201)
def add_student(
    classroom_id: int,
    data: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _verify_classroom(db, classroom_id, current_user.id)
    student = Student(classroom_id=classroom_id, **data.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("/{classroom_id}/students", response_model=list[StudentResponse])
def list_students(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _verify_classroom(db, classroom_id, current_user.id)
    students = db.query(Student).filter(Student.classroom_id == classroom_id).all()
    return students


@router.post("/{classroom_id}/subjects", response_model=SubjectResponse, status_code=201)
def add_subject(
    classroom_id: int,
    data: SubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _verify_classroom(db, classroom_id, current_user.id)
    subject = Subject(classroom_id=classroom_id, **data.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


@router.get("/{classroom_id}/subjects", response_model=list[SubjectResponse])
def list_subjects(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _verify_classroom(db, classroom_id, current_user.id)
    subjects = db.query(Subject).filter(Subject.classroom_id == classroom_id).all()
    return subjects
