from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="teacher")  # teacher | admin
    school_name = Column(String, nullable=True)
    department = Column(String, nullable=True)
    preferred_provider = Column(String, default="groq")
    encrypted_groq_key = Column(Text, nullable=True)
    encrypted_openrouter_key = Column(Text, nullable=True)
    encrypted_openai_key = Column(Text, nullable=True)
    encrypted_gemini_key = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    classrooms = relationship("Classroom", back_populates="teacher", cascade="all, delete-orphan")
    notes = relationship("TeacherNote", back_populates="teacher", cascade="all, delete-orphan")
