from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.classroom import Classroom
from models.student import Student
from services.auth_service import get_current_user
from services.report_service import generate_student_pdf, generate_class_pdf
import io

router = APIRouter(prefix="/export", tags=["Export"])


@router.get("/student/{student_id}/report")
def export_student_report(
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

    pdf_bytes = generate_student_pdf(db, student_id)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=student_{student_id}_report.pdf"},
    )


@router.get("/class/{classroom_id}/report")
def export_class_report(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    pdf_bytes = generate_class_pdf(db, classroom_id)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=class_{classroom_id}_report.pdf"},
    )
