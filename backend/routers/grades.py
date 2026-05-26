from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.grade_entry import GradeEntry
from models.student import Student
from models.classroom import Classroom
from schemas.grade import GradeCreate, GradeUpdate, GradeResponse, CSVImportResponse
from services.auth_service import get_current_user
from services.csv_import_service import import_csv, preview_csv

router = APIRouter(prefix="/grades", tags=["Grades"])


@router.post("", response_model=GradeResponse, status_code=201)
def add_grade(
    data: GradeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if data.marks_obtained > data.max_marks:
        raise HTTPException(status_code=400, detail="Marks cannot exceed maximum marks for this subject")

    student = db.query(Student).filter(Student.id == data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    classroom = db.query(Classroom).filter(
        Classroom.id == student.classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=403, detail="Not authorized")

    percentage = (data.marks_obtained / data.max_marks) * 100 if data.max_marks > 0 else 0
    entry = GradeEntry(
        student_id=data.student_id,
        subject_id=data.subject_id,
        assessment_name=data.assessment_name,
        assessment_type=data.assessment_type,
        marks_obtained=data.marks_obtained,
        max_marks=data.max_marks,
        percentage=round(percentage, 2),
        grade_date=data.grade_date,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.put("/{grade_id}", response_model=GradeResponse)
def update_grade(
    grade_id: int,
    data: GradeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = db.query(GradeEntry).filter(GradeEntry.id == grade_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Grade entry not found")

    student = db.query(Student).filter(Student.id == entry.student_id).first()
    classroom = db.query(Classroom).filter(
        Classroom.id == student.classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=403, detail="Not authorized")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(entry, field, value)

    marks = update_data.get("marks_obtained", entry.marks_obtained)
    max_m = update_data.get("max_marks", entry.max_marks)
    if marks > max_m:
        raise HTTPException(status_code=400, detail="Marks cannot exceed maximum marks")
    entry.percentage = round((marks / max_m) * 100, 2) if max_m > 0 else 0

    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{grade_id}", status_code=204)
def delete_grade(
    grade_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = db.query(GradeEntry).filter(GradeEntry.id == grade_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Grade entry not found")

    student = db.query(Student).filter(Student.id == entry.student_id).first()
    classroom = db.query(Classroom).filter(
        Classroom.id == student.classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=403, detail="Not authorized")

    db.delete(entry)
    db.commit()


@router.post("/import", response_model=CSVImportResponse)
async def import_grades(
    file: UploadFile = File(...),
    classroom_id: int = Form(...),
    assessment_name: str = Form("Import"),
    assessment_type: str = Form("assignment"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    content = await file.read()
    result = import_csv(content, classroom_id, db, assessment_name, assessment_type)
    return CSVImportResponse(**result)


@router.post("/preview")
async def preview_grades(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    return preview_csv(content)
