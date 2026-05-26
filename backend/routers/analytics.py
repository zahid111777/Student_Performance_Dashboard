from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.classroom import Classroom
from models.student import Student
from services.auth_service import get_current_user
from services.analytics_service import (
    full_class_analytics, grade_distribution_histogram, full_student_analytics,
)
from services.at_risk_service import identify_at_risk_students

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/class/{classroom_id}")
def get_class_analytics(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    return full_class_analytics(db, classroom_id)


@router.get("/class/{classroom_id}/distribution/{subject_id}")
def get_distribution(
    classroom_id: int,
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    return grade_distribution_histogram(db, classroom_id, subject_id)


@router.get("/class/{classroom_id}/at-risk")
def get_at_risk(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    return identify_at_risk_students(db, classroom_id)


@router.get("/student/{student_id}")
def get_student_analytics(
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
    return full_student_analytics(db, student_id)
