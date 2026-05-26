import pandas as pd
import io
from typing import Tuple
from sqlalchemy.orm import Session
from models.student import Student
from models.subject import Subject
from models.grade_entry import GradeEntry
from datetime import date


def detect_format(df: pd.DataFrame) -> str:
    long_columns = {"student_name", "subject", "assessment", "marks", "max_marks"}
    if long_columns.issubset({c.lower().strip() for c in df.columns}):
        return "long"
    return "wide"


def validate_marks(df: pd.DataFrame, marks_col: str, max_marks_val: float) -> Tuple[pd.DataFrame, list]:
    warnings = []
    mask_negative = df[marks_col] < 0
    mask_over = df[marks_col] > max_marks_val
    if mask_negative.any():
        warnings.append(f"{mask_negative.sum()} rows have negative marks — skipped")
    if mask_over.any():
        warnings.append(f"{mask_over.sum()} rows have marks exceeding max ({max_marks_val}) — skipped")
    valid = df[~mask_negative & ~mask_over].copy()
    return valid, warnings


def import_wide_format(
    df: pd.DataFrame,
    classroom_id: int,
    assessment_name: str,
    assessment_type: str,
    db: Session,
) -> dict:
    warnings = []
    errors = []
    rows_imported = 0

    name_col = None
    roll_col = None
    for col in df.columns:
        cl = col.lower().strip()
        if cl in ("student_name", "student", "name"):
            name_col = col
        elif cl in ("roll_no", "roll_number", "roll", "id"):
            roll_col = col

    if not name_col:
        return {"rows_imported": 0, "warnings": [], "errors": ["No student name column found"]}

    subject_columns = [c for c in df.columns if c not in (name_col, roll_col) and roll_col != c]

    subjects_map = {}
    for sc in subject_columns:
        subj = db.query(Subject).filter(
            Subject.classroom_id == classroom_id, Subject.name == sc.strip()
        ).first()
        if not subj:
            subj = Subject(classroom_id=classroom_id, name=sc.strip())
            db.add(subj)
            db.flush()
        subjects_map[sc] = subj

    for _, row in df.iterrows():
        student_name = str(row[name_col]).strip()
        if not student_name or student_name == "nan":
            warnings.append(f"Empty student name in row — skipped")
            continue

        roll = str(row.get(roll_col, "")).strip() if roll_col else None
        if roll == "nan":
            roll = None

        student = db.query(Student).filter(
            Student.classroom_id == classroom_id,
            Student.student_name == student_name,
        ).first()
        if not student:
            student = Student(
                classroom_id=classroom_id,
                student_name=student_name,
                roll_number=roll,
            )
            db.add(student)
            db.flush()

        for sc in subject_columns:
            try:
                marks = float(row[sc])
            except (ValueError, TypeError):
                continue

            if marks < 0:
                warnings.append(f"Negative marks for {student_name} in {sc} — skipped")
                continue

            max_m = subjects_map[sc].max_marks
            if marks > max_m:
                warnings.append(f"Marks {marks} > max {max_m} for {student_name} in {sc} — skipped")
                continue

            percentage = (marks / max_m) * 100 if max_m > 0 else 0
            entry = GradeEntry(
                student_id=student.id,
                subject_id=subjects_map[sc].id,
                assessment_name=assessment_name,
                assessment_type=assessment_type,
                marks_obtained=marks,
                max_marks=max_m,
                percentage=percentage,
                grade_date=date.today(),
            )
            db.add(entry)
            rows_imported += 1

    db.commit()
    return {"rows_imported": rows_imported, "warnings": warnings, "errors": errors}


def import_long_format(
    df: pd.DataFrame,
    classroom_id: int,
    db: Session,
) -> dict:
    warnings = []
    errors = []
    rows_imported = 0

    col_map = {}
    for col in df.columns:
        cl = col.lower().strip()
        if cl in ("student_name", "student", "name"):
            col_map["student_name"] = col
        elif cl == "subject":
            col_map["subject"] = col
        elif cl in ("assessment", "assessment_name"):
            col_map["assessment"] = col
        elif cl == "marks":
            col_map["marks"] = col
        elif cl in ("max_marks", "max"):
            col_map["max_marks"] = col
        elif cl in ("date", "grade_date"):
            col_map["date"] = col
        elif cl in ("type", "assessment_type"):
            col_map["type"] = col

    required = ["student_name", "subject", "marks"]
    for r in required:
        if r not in col_map:
            return {"rows_imported": 0, "warnings": [], "errors": [f"Missing required column: {r}"]}

    for _, row in df.iterrows():
        student_name = str(row[col_map["student_name"]]).strip()
        subject_name = str(row[col_map["subject"]]).strip()
        if not student_name or student_name == "nan" or not subject_name or subject_name == "nan":
            warnings.append("Empty student/subject — skipped")
            continue

        try:
            marks = float(row[col_map["marks"]])
        except (ValueError, TypeError):
            warnings.append(f"Invalid marks for {student_name} — skipped")
            continue

        max_m = float(row.get(col_map.get("max_marks", ""), 100)) if "max_marks" in col_map else 100.0
        try:
            max_m = float(max_m)
        except (ValueError, TypeError):
            max_m = 100.0

        if marks < 0:
            warnings.append(f"Negative marks for {student_name} — skipped")
            continue
        if marks > max_m:
            warnings.append(f"Marks {marks} > max {max_m} for {student_name} — skipped")
            continue

        assessment = str(row.get(col_map.get("assessment", ""), "Assessment")).strip()
        if assessment == "nan":
            assessment = "Assessment"
        a_type = str(row.get(col_map.get("type", ""), "assignment")).strip()
        if a_type == "nan":
            a_type = "assignment"

        subj = db.query(Subject).filter(
            Subject.classroom_id == classroom_id, Subject.name == subject_name
        ).first()
        if not subj:
            subj = Subject(classroom_id=classroom_id, name=subject_name, max_marks=max_m)
            db.add(subj)
            db.flush()

        student = db.query(Student).filter(
            Student.classroom_id == classroom_id,
            Student.student_name == student_name,
        ).first()
        if not student:
            student = Student(classroom_id=classroom_id, student_name=student_name)
            db.add(student)
            db.flush()

        percentage = (marks / max_m) * 100 if max_m > 0 else 0

        g_date = date.today()
        if "date" in col_map:
            try:
                g_date = pd.to_datetime(row[col_map["date"]]).date()
            except Exception:
                pass

        entry = GradeEntry(
            student_id=student.id,
            subject_id=subj.id,
            assessment_name=assessment,
            assessment_type=a_type,
            marks_obtained=marks,
            max_marks=max_m,
            percentage=percentage,
            grade_date=g_date,
        )
        db.add(entry)
        rows_imported += 1

    db.commit()
    return {"rows_imported": rows_imported, "warnings": warnings, "errors": errors}


def import_csv(
    file_content: bytes,
    classroom_id: int,
    db: Session,
    assessment_name: str = "Import",
    assessment_type: str = "assignment",
) -> dict:
    try:
        df = pd.read_csv(io.BytesIO(file_content))
    except Exception as e:
        return {"rows_imported": 0, "warnings": [], "errors": [f"Failed to parse CSV: {str(e)}"]}

    df = df.dropna(how="all")
    if df.empty:
        return {"rows_imported": 0, "warnings": [], "errors": ["CSV file is empty"]}

    fmt = detect_format(df)
    if fmt == "long":
        return import_long_format(df, classroom_id, db)
    else:
        return import_wide_format(df, classroom_id, assessment_name, assessment_type, db)


def preview_csv(file_content: bytes) -> dict:
    try:
        df = pd.read_csv(io.BytesIO(file_content))
    except Exception as e:
        return {"error": str(e), "rows": [], "columns": [], "format": "unknown"}

    df = df.dropna(how="all")
    fmt = detect_format(df)
    preview_rows = df.head(10).fillna("").to_dict(orient="records")
    return {
        "columns": list(df.columns),
        "rows": preview_rows,
        "total_rows": len(df),
        "format": fmt,
    }
