from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    classroom_id = Column(Integer, ForeignKey("classrooms.id"), nullable=False)
    student_name = Column(String, nullable=False)
    roll_number = Column(String, nullable=True)
    gender = Column(String, nullable=True)  # male | female | other
    attendance_percentage = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    classroom = relationship("Classroom", back_populates="students")
    grade_entries = relationship("GradeEntry", back_populates="student", cascade="all, delete-orphan")
    teacher_notes = relationship("TeacherNote", back_populates="student", cascade="all, delete-orphan")
