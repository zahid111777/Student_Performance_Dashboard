"""
Seed script: creates a dummy teacher + full test data for all modules.
Uses direct DB operations for speed. Run from backend dir:
    cd backend && .venv\\Scripts\\python.exe seed_data.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import random
from datetime import date, datetime, timedelta, timezone
from database import engine, Base, SessionLocal
from models.user import User
from models.classroom import Classroom
from models.student import Student
from models.subject import Subject
from models.grade_entry import GradeEntry
from models.teacher_note import TeacherNote
from services.auth_service import hash_password

# Create tables
Base.metadata.create_all(bind=engine)
db = SessionLocal()

try:
    # ── 1. Create teacher ─────────────────────────────────────────────
    print("=== Creating teacher ===")
    existing = db.query(User).filter(User.email == "ahmad@test.com").first()
    if existing:
        print("  User already exists, deleting old data...")
        db.delete(existing)
        db.commit()

    teacher = User(
        full_name="Ahmad Raza Khan",
        email="ahmad@test.com",
        hashed_password=hash_password("demo1234"),
        role="teacher",
        school_name="Lahore Grammar School",
        department="Science",
    )
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    print(f"  Created teacher: {teacher.email} (id={teacher.id})")

    # ── 2. Create classrooms ──────────────────────────────────────────
    print("=== Creating classrooms ===")
    classrooms_data = [
        {"name": "Class 10-A", "grade_level": "Grade 10", "academic_year": "2025-2026"},
        {"name": "Class 9-B", "grade_level": "Grade 9", "academic_year": "2025-2026"},
    ]
    classrooms = []
    for c in classrooms_data:
        cr = Classroom(teacher_id=teacher.id, **c)
        db.add(cr)
        db.commit()
        db.refresh(cr)
        classrooms.append(cr)
        print(f"  Classroom '{cr.name}' (id={cr.id})")

    CID = classrooms[0].id

    # ── 3. Add subjects ───────────────────────────────────────────────
    print("=== Adding subjects ===")
    subject_names = ["Mathematics", "English", "Science", "History", "Computer Science"]
    subjects = []
    for s in subject_names:
        subj = Subject(classroom_id=CID, name=s, weight=1.0)
        db.add(subj)
        db.commit()
        db.refresh(subj)
        subjects.append(subj)
        print(f"  Subject '{s}' (id={subj.id})")

    # ── 4. Add students ───────────────────────────────────────────────
    print("=== Adding students ===")
    students_data = [
        {"student_name": "Ayesha Malik", "roll_number": "101", "gender": "Female", "attendance_percentage": 92.0},
        {"student_name": "Bilal Ahmed", "roll_number": "102", "gender": "Male", "attendance_percentage": 88.5},
        {"student_name": "Hamza Siddiqui", "roll_number": "103", "gender": "Male", "attendance_percentage": 65.0},
        {"student_name": "Fatima Noor", "roll_number": "104", "gender": "Female", "attendance_percentage": 95.0},
        {"student_name": "Zainab Shah", "roll_number": "105", "gender": "Female", "attendance_percentage": 78.0},
        {"student_name": "Usman Tariq", "roll_number": "106", "gender": "Male", "attendance_percentage": 70.0},
        {"student_name": "Sana Iqbal", "roll_number": "107", "gender": "Female", "attendance_percentage": 55.0},
        {"student_name": "Omar Farooq", "roll_number": "108", "gender": "Male", "attendance_percentage": 91.0},
    ]
    students = []
    for st in students_data:
        s = Student(classroom_id=CID, **st)
        db.add(s)
        db.commit()
        db.refresh(s)
        students.append(s)
        print(f"  Student '{s.student_name}' (id={s.id})")

    # ── 5. Add grades (3 assessments per student per subject) ─────────
    print("=== Adding grades ===")
    assessment_types = ["quiz", "midterm", "final"]
    assessment_names = ["Quiz 1", "Midterm Exam", "Final Exam"]

    score_profiles = {
        0: (75, 95),   # Ayesha - high
        1: (60, 85),   # Bilal - good
        2: (25, 50),   # Hamza - at risk
        3: (70, 90),   # Fatima - high
        4: (45, 65),   # Zainab - average
        5: (35, 55),   # Usman - below avg
        6: (30, 45),   # Sana - at risk
        7: (65, 85),   # Omar - good
    }

    grade_count = 0
    for si, student in enumerate(students):
        lo, hi = score_profiles.get(si, (50, 70))
        for subj in subjects:
            for ai, (atype, aname) in enumerate(zip(assessment_types, assessment_names)):
                marks = round(random.uniform(lo, hi), 1)
                # Make Hamza decline over assessments
                if si == 2:
                    marks = round(random.uniform(max(5, lo - ai*5), max(10, hi - ai*10)), 1)
                # Make Sana have consistently low scores
                if si == 6:
                    marks = round(random.uniform(20, 40), 1)
                gdate = date(2025, 8, 1) + timedelta(days=ai * 60)
                percentage = round((marks / 100.0) * 100, 2)
                entry = GradeEntry(
                    student_id=student.id,
                    subject_id=subj.id,
                    assessment_name=aname,
                    assessment_type=atype,
                    marks_obtained=marks,
                    max_marks=100.0,
                    percentage=percentage,
                    grade_date=gdate,
                )
                db.add(entry)
                grade_count += 1
    db.commit()
    print(f"  Created {grade_count} grade entries")

    # ── 6. Add teacher notes ──────────────────────────────────────────
    print("=== Adding teacher notes ===")
    notes_data = [
        (0, "Ayesha consistently participates in class and helps other students.", "positive"),
        (0, "Excellent performance on the science project presentation.", "positive"),
        (2, "Hamza has been missing assignments frequently. Need to schedule parent meeting.", "concern"),
        (2, "Showed improvement in last quiz after extra tutoring sessions.", "positive"),
        (4, "Zainab needs additional support in Mathematics. Consider peer tutoring.", "concern"),
        (6, "Sana's attendance is declining. Called parent - family situation.", "concern"),
        (6, "Sana responded well to one-on-one mentoring session.", "positive"),
        (7, "Omar is a strong candidate for the math olympiad team.", "positive"),
    ]
    for idx, content, ntype in notes_data:
        note = TeacherNote(
            student_id=students[idx].id,
            teacher_id=teacher.id,
            content=content,
            note_type=ntype,
        )
        db.add(note)
    db.commit()
    print(f"  Created {len(notes_data)} teacher notes")

    # ── 7. Add data to second classroom ───────────────────────────────
    if len(classrooms) > 1:
        CID2 = classrooms[1].id
        print(f"=== Adding data to second classroom (id={CID2}) ===")
        for s in ["Mathematics", "English", "Urdu"]:
            db.add(Subject(classroom_id=CID2, name=s, weight=1.0))
        db.commit()

        extra_students = [
            {"student_name": "Hira Javed", "roll_number": "201", "gender": "Female", "attendance_percentage": 90.0},
            {"student_name": "Ali Hassan", "roll_number": "202", "gender": "Male", "attendance_percentage": 82.0},
            {"student_name": "Maryam Rashid", "roll_number": "203", "gender": "Female", "attendance_percentage": 87.0},
        ]
        for st in extra_students:
            db.add(Student(classroom_id=CID2, **st))
        db.commit()
        print("  Second classroom populated")

    # ── 8. Verify ─────────────────────────────────────────────────────
    print("\n=== Verification ===")
    total_students = db.query(Student).count()
    total_grades = db.query(GradeEntry).count()
    total_notes = db.query(TeacherNote).count()
    total_subjects = db.query(Subject).count()
    print(f"  Users: {db.query(User).count()}")
    print(f"  Classrooms: {db.query(Classroom).count()}")
    print(f"  Students: {total_students}")
    print(f"  Subjects: {total_subjects}")
    print(f"  Grade entries: {total_grades}")
    print(f"  Teacher notes: {total_notes}")

    print("\n" + "="*50)
    print("SEED COMPLETE!")
    print("="*50)
    print(f"\n  Login credentials:")
    print(f"    Email:    ahmad@test.com")
    print(f"    Password: demo1234")
    print(f"\n  Open: http://localhost:3000/login")

finally:
    db.close()
