import numpy as np
from sqlalchemy.orm import Session
from models.student import Student
from models.grade_entry import GradeEntry
from models.subject import Subject
from services.analytics_service import student_overall_average, student_subject_profile, student_trend


def identify_at_risk_students(db: Session, classroom_id: int) -> list:
    students = db.query(Student).filter(
        Student.classroom_id == classroom_id, Student.is_active == True
    ).all()
    if not students:
        return []

    all_averages = []
    student_data = []

    for s in students:
        avg = student_overall_average(db, s.id)
        all_averages.append(avg)
        profile = student_subject_profile(db, s.id)
        trend_data = student_trend(db, s.id)
        student_data.append({
            "student": s,
            "average": avg,
            "profile": profile,
            "trend": trend_data,
        })

    class_mean = float(np.mean(all_averages)) if all_averages else 0
    class_std = float(np.std(all_averages)) if len(all_averages) > 1 else 0

    results = []
    for sd in student_data:
        s = sd["student"]
        avg = sd["average"]
        profile = sd["profile"]
        trend_data = sd["trend"]
        criteria = []

        # Criterion 1: Overall average below 50%
        if avg < 50:
            criteria.append("Overall average below 50%")

        # Criterion 2: Failing (< 40%) in 2+ subjects
        failing_subjects = [p for p in profile if p["average"] < 40]
        if len(failing_subjects) >= 2:
            criteria.append(f"Failing in {len(failing_subjects)} subjects")

        # Criterion 3: Declining trend (need 3+ data points)
        if len(trend_data) >= 3:
            recent = [t["percentage"] for t in trend_data[-3:]]
            diffs = [recent[i + 1] - recent[i] for i in range(len(recent) - 1)]
            if all(d < 0 for d in diffs):
                criteria.append("Declining performance trend")
            else:
                if len(trend_data) >= 3:
                    x = np.arange(len(trend_data))
                    y = np.array([t["percentage"] for t in trend_data])
                    if len(x) > 1:
                        slope = np.polyfit(x, y, 1)[0]
                        if slope < -5:
                            criteria.append(f"Steep declining trend (slope: {slope:.1f})")

        # Criterion 4: Attendance below 75%
        if s.attendance_percentage is not None and s.attendance_percentage < 75:
            criteria.append(f"Low attendance ({s.attendance_percentage}%)")

        # Criterion 5: Z-score < -1.5
        if class_std > 0:
            z_score = (avg - class_mean) / class_std
            if z_score < -1.5:
                criteria.append(f"Significantly below class average (z={z_score:.2f})")

        if not criteria:
            continue

        # Determine risk level
        if len(criteria) >= 3:
            risk_level = "Critical"
        elif len(criteria) >= 2:
            risk_level = "High"
        else:
            risk_level = "Moderate"

        weakest = min(profile, key=lambda x: x["average"])["subject"] if profile else "N/A"

        # Trend direction
        if len(trend_data) >= 2:
            recent_pcts = [t["percentage"] for t in trend_data[-3:]]
            if len(recent_pcts) >= 2:
                trend_dir = "declining" if recent_pcts[-1] < recent_pcts[0] else "improving"
            else:
                trend_dir = "stable"
        else:
            trend_dir = "insufficient data"

        results.append({
            "student_id": s.id,
            "student_name": s.student_name,
            "risk_level": risk_level,
            "criteria_triggered": criteria,
            "current_average": avg,
            "class_average": round(class_mean, 2),
            "weakest_subject": weakest,
            "trend_direction": trend_dir,
        })

    results.sort(key=lambda x: {"Critical": 0, "High": 1, "Moderate": 2}.get(x["risk_level"], 3))
    return results
