from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.classroom import Classroom
from models.student import Student
from services.auth_service import get_current_user
from services.insight_service import generate_class_summary, generate_student_report, generate_intervention

router = APIRouter(prefix="/insights", tags=["AI Insights"])


@router.post("/class/{classroom_id}")
def class_insight(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    try:
        return generate_class_summary(db, classroom_id, current_user.preferred_provider)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/student/{student_id}/report")
def student_report(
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
    try:
        return generate_student_report(db, student_id, current_user.preferred_provider)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/student/{student_id}/intervention")
def student_intervention(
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
    try:
        return generate_intervention(db, student_id, current_user.preferred_provider)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
