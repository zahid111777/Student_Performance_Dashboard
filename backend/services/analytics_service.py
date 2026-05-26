import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from models.grade_entry import GradeEntry
from models.student import Student
from models.subject import Subject
from models.classroom import Classroom


def _get_grades_df(db: Session, classroom_id: int) -> pd.DataFrame:
    grades = (
        db.query(
            GradeEntry.student_id,
            Student.student_name,
            GradeEntry.subject_id,
            Subject.name.label("subject_name"),
            Subject.weight,
            GradeEntry.assessment_name,
            GradeEntry.assessment_type,
            GradeEntry.marks_obtained,
            GradeEntry.max_marks,
            GradeEntry.percentage,
            GradeEntry.grade_date,
        )
        .join(Student, GradeEntry.student_id == Student.id)
        .join(Subject, GradeEntry.subject_id == Subject.id)
        .filter(Student.classroom_id == classroom_id, Student.is_active == True)
        .all()
    )
    if not grades:
        return pd.DataFrame()
    return pd.DataFrame(grades, columns=[
        "student_id", "student_name", "subject_id", "subject_name", "weight",
        "assessment_name", "assessment_type", "marks_obtained", "max_marks",
        "percentage", "grade_date",
    ])


def class_average_per_subject(db: Session, classroom_id: int) -> dict:
    df = _get_grades_df(db, classroom_id)
    if df.empty:
        return {}
    result = {}
    for subj, group in df.groupby("subject_name"):
        pcts = group["percentage"]
        pass_count = (pcts >= 40).sum()
        result[subj] = {
            "mean": round(float(pcts.mean()), 2),
            "std": round(float(pcts.std()), 2) if len(pcts) > 1 else 0,
            "median": round(float(pcts.median()), 2),
            "min": round(float(pcts.min()), 2),
            "max": round(float(pcts.max()), 2),
            "pass_rate": round(float(pass_count / len(pcts) * 100), 2) if len(pcts) > 0 else 0,
            "count": int(len(pcts)),
        }
    return result


def grade_distribution_histogram(db: Session, classroom_id: int, subject_id: int) -> dict:
    df = _get_grades_df(db, classroom_id)
    if df.empty:
        return {"buckets": [], "counts": []}
    subj_df = df[df["subject_id"] == subject_id]
    if subj_df.empty:
        return {"buckets": [], "counts": []}
    bins = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    labels = ["0-10", "10-20", "20-30", "30-40", "40-50", "50-60", "60-70", "70-80", "80-90", "90-100"]
    cut = pd.cut(subj_df["percentage"], bins=bins, labels=labels, include_lowest=True)
    counts = cut.value_counts().reindex(labels, fill_value=0)
    return {"buckets": labels, "counts": counts.tolist()}


def subject_comparison_bars(db: Session, classroom_id: int) -> list:
    stats = class_average_per_subject(db, classroom_id)
    result = [{"subject": k, **v} for k, v in stats.items()]
    result.sort(key=lambda x: x["mean"], reverse=True)
    return result


def class_trend_over_assessments(db: Session, classroom_id: int) -> list:
    df = _get_grades_df(db, classroom_id)
    if df.empty:
        return []
    trend = df.groupby("assessment_name")["percentage"].mean().reset_index()
    trend.columns = ["assessment", "average"]
    trend["average"] = trend["average"].round(2)
    return trend.to_dict(orient="records")


def student_overall_average(db: Session, student_id: int) -> float:
    grades = db.query(GradeEntry).filter(GradeEntry.student_id == student_id).all()
    if not grades:
        return 0.0
    subjects = {}
    for g in grades:
        if g.subject_id not in subjects:
            subjects[g.subject_id] = {"total_pct": 0, "count": 0, "weight": 1.0}
        subjects[g.subject_id]["total_pct"] += g.percentage
        subjects[g.subject_id]["count"] += 1

    for sid in subjects:
        subj = db.query(Subject).filter(Subject.id == sid).first()
        if subj:
            subjects[sid]["weight"] = subj.weight

    weighted_sum = sum(
        (s["total_pct"] / s["count"]) * s["weight"]
        for s in subjects.values()
    )
    total_weight = sum(s["weight"] for s in subjects.values())
    return round(weighted_sum / total_weight, 2) if total_weight > 0 else 0.0


def student_subject_profile(db: Session, student_id: int) -> list:
    grades = (
        db.query(
            Subject.name,
            GradeEntry.percentage,
        )
        .join(Subject, GradeEntry.subject_id == Subject.id)
        .filter(GradeEntry.student_id == student_id)
        .all()
    )
    if not grades:
        return []
    df = pd.DataFrame(grades, columns=["subject", "percentage"])
    return df.groupby("subject")["percentage"].mean().round(2).reset_index().rename(
        columns={"percentage": "average"}
    ).to_dict(orient="records")


def student_rank(db: Session, student_id: int, classroom_id: int) -> dict:
    students = db.query(Student).filter(
        Student.classroom_id == classroom_id, Student.is_active == True
    ).all()
    if not students:
        return {"rank": 0, "total": 0, "percentile": 0}

    averages = []
    for s in students:
        avg = student_overall_average(db, s.id)
        averages.append({"student_id": s.id, "average": avg})

    averages.sort(key=lambda x: x["average"], reverse=True)
    total = len(averages)
    rank = next((i + 1 for i, a in enumerate(averages) if a["student_id"] == student_id), total)
    percentile = round(((total - rank) / total) * 100, 1) if total > 1 else 100
    return {"rank": rank, "total": total, "percentile": percentile}


def student_trend(db: Session, student_id: int, subject_id: int = None) -> list:
    query = db.query(GradeEntry).filter(GradeEntry.student_id == student_id)
    if subject_id:
        query = query.filter(GradeEntry.subject_id == subject_id)
    grades = query.order_by(GradeEntry.grade_date).all()
    return [
        {
            "assessment": g.assessment_name,
            "percentage": g.percentage,
            "date": str(g.grade_date) if g.grade_date else None,
        }
        for g in grades
    ]


def top_students(db: Session, classroom_id: int, n: int = 5) -> list:
    students = db.query(Student).filter(
        Student.classroom_id == classroom_id, Student.is_active == True
    ).all()
    averages = [
        {"student_id": s.id, "student_name": s.student_name, "average": student_overall_average(db, s.id)}
        for s in students
    ]
    averages.sort(key=lambda x: x["average"], reverse=True)
    return averages[:n]


def bottom_students(db: Session, classroom_id: int, n: int = 5) -> list:
    students = db.query(Student).filter(
        Student.classroom_id == classroom_id, Student.is_active == True
    ).all()
    averages = [
        {"student_id": s.id, "student_name": s.student_name, "average": student_overall_average(db, s.id)}
        for s in students
    ]
    averages.sort(key=lambda x: x["average"])
    return averages[:n]


def performance_tier(percentile: float) -> str:
    if percentile >= 80:
        return "Excellent"
    elif percentile >= 50:
        return "Good"
    elif percentile >= 20:
        return "Average"
    else:
        return "Needs Support"


def full_class_analytics(db: Session, classroom_id: int) -> dict:
    student_count = db.query(Student).filter(
        Student.classroom_id == classroom_id, Student.is_active == True
    ).count()
    subject_stats = class_average_per_subject(db, classroom_id)
    comparison = subject_comparison_bars(db, classroom_id)
    trend = class_trend_over_assessments(db, classroom_id)
    top = top_students(db, classroom_id)
    bottom = bottom_students(db, classroom_id)

    overall_avg = np.mean([s["mean"] for s in subject_stats.values()]) if subject_stats else 0
    overall_pass = np.mean([s["pass_rate"] for s in subject_stats.values()]) if subject_stats else 0

    return {
        "student_count": student_count,
        "class_average": round(float(overall_avg), 2),
        "pass_rate": round(float(overall_pass), 2),
        "subject_stats": subject_stats,
        "subject_comparison": comparison,
        "trend": trend,
        "top_students": top,
        "bottom_students": bottom,
    }


def full_student_analytics(db: Session, student_id: int) -> dict:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        return {}
    avg = student_overall_average(db, student_id)
    profile = student_subject_profile(db, student_id)
    rank_data = student_rank(db, student_id, student.classroom_id)
    trend_data = student_trend(db, student_id)
    tier = performance_tier(rank_data["percentile"])
    return {
        "student_id": student_id,
        "student_name": student.student_name,
        "overall_average": avg,
        "subject_profile": profile,
        "rank": rank_data["rank"],
        "total_students": rank_data["total"],
        "percentile": rank_data["percentile"],
        "tier": tier,
        "trend": trend_data,
    }
