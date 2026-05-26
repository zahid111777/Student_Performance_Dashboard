from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.classroom import Classroom
from schemas.classroom import ClassroomCreate, ClassroomUpdate, ClassroomResponse
from services.auth_service import get_current_user

router = APIRouter(prefix="/classrooms", tags=["Classrooms"])


@router.post("", response_model=ClassroomResponse, status_code=201)
def create_classroom(
    data: ClassroomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = Classroom(
        teacher_id=current_user.id,
        name=data.name,
        academic_year=data.academic_year,
        grade_level=data.grade_level,
    )
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return ClassroomResponse(
        id=classroom.id,
        teacher_id=classroom.teacher_id,
        name=classroom.name,
        academic_year=classroom.academic_year,
        grade_level=classroom.grade_level,
        student_count=len(classroom.students),
        created_at=classroom.created_at,
    )


@router.get("", response_model=list[ClassroomResponse])
def list_classrooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classrooms = db.query(Classroom).filter(Classroom.teacher_id == current_user.id).all()
    return [
        ClassroomResponse(
            id=c.id,
            teacher_id=c.teacher_id,
            name=c.name,
            academic_year=c.academic_year,
            grade_level=c.grade_level,
            student_count=len(c.students),
            created_at=c.created_at,
        )
        for c in classrooms
    ]


@router.get("/{classroom_id}", response_model=ClassroomResponse)
def get_classroom(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    return ClassroomResponse(
        id=classroom.id,
        teacher_id=classroom.teacher_id,
        name=classroom.name,
        academic_year=classroom.academic_year,
        grade_level=classroom.grade_level,
        student_count=len(classroom.students),
        created_at=classroom.created_at,
    )


@router.delete("/{classroom_id}", status_code=204)
def delete_classroom(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    classroom = db.query(Classroom).filter(
        Classroom.id == classroom_id, Classroom.teacher_id == current_user.id
    ).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    db.delete(classroom)
    db.commit()
