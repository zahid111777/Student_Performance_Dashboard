from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.classroom import Classroom
from models.student import Student
from models.grade_entry import GradeEntry
from schemas.user import UserResponse
from services.auth_service import require_admin

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def admin_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    total_teachers = db.query(User).filter(User.role == "teacher").count()
    total_classrooms = db.query(Classroom).count()
    total_students = db.query(Student).count()
    total_grades = db.query(GradeEntry).count()
    return {
        "total_teachers": total_teachers,
        "total_classrooms": total_classrooms,
        "total_students": total_students,
        "total_grade_entries": total_grades,
    }


@router.get("/users", response_model=list[UserResponse])
def admin_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    users = db.query(User).all()
    return users


@router.put("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate yourself")
    user.is_active = not user.is_active
    db.commit()
    return {"message": f"User {'deactivated' if not user.is_active else 'activated'}", "is_active": user.is_active}
