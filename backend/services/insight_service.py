import json
from sqlalchemy.orm import Session
from services.llm_service import call_llm
from services.analytics_service import full_class_analytics, full_student_analytics
from services.at_risk_service import identify_at_risk_students
from models.classroom import Classroom
from models.student import Student
from models.teacher_note import TeacherNote


def generate_class_summary(db: Session, classroom_id: int, preferred_provider: str = None) -> dict:
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise ValueError("Classroom not found")

    analytics = full_class_analytics(db, classroom_id)
    at_risk = identify_at_risk_students(db, classroom_id)

    prompt = f"""You are an experienced educator. Generate a class performance summary.

IMPORTANT: Use ONLY the pre-calculated data below. Do not invent numbers.

Class: {classroom.name}, {analytics['student_count']} students
Academic Year: {classroom.academic_year or 'N/A'}

Pre-calculated statistics:
- Class average: {analytics['class_average']}%
- Pass rate: {analytics['pass_rate']}%
- Subject comparison: {json.dumps(analytics['subject_stats'])}
- At-risk students: {len(at_risk)} ({round(len(at_risk) / analytics['student_count'] * 100, 1) if analytics['student_count'] > 0 else 0}%)

Write a 120-word class performance summary:
1. Overall class standing
2. Strongest and weakest subject
3. Trend compared to previous assessment
4. Specific concern about at-risk students
5. One class-wide recommendation

Be analytical and specific. Use percentages from the data."""

    result = call_llm(prompt, preferred_provider=preferred_provider)
    return {
        "summary": result["content"],
        "provider_used": result["provider_used"],
        "model_used": result["model_used"],
        "analytics": analytics,
    }


def generate_student_report(db: Session, student_id: int, preferred_provider: str = None) -> dict:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise ValueError("Student not found")

    analytics = full_student_analytics(db, student_id)
    classroom = db.query(Classroom).filter(Classroom.id == student.classroom_id).first()

    notes = db.query(TeacherNote).filter(TeacherNote.student_id == student_id).order_by(
        TeacherNote.created_at.desc()
    ).limit(5).all()
    notes_text = "; ".join([n.content for n in notes]) if notes else "No teacher notes available."

    at_risk = identify_at_risk_students(db, student.classroom_id)
    risk_flags = [r for r in at_risk if r["student_id"] == student_id]

    prompt = f"""You are writing a student progress report for parents.

Student: {student.student_name}
Class: {classroom.name if classroom else 'N/A'}

Pre-calculated student data:
- Overall average: {analytics['overall_average']}% (Class rank: {analytics['rank']}/{analytics['total_students']})
- Subject scores: {json.dumps(analytics['subject_profile'])}
- Performance tier: {analytics['tier']}
- At-risk flags: {json.dumps(risk_flags[0]['criteria_triggered'] if risk_flags else [])}
- Teacher notes: {notes_text}

Write a 200-word parent report:
1. Opening: overall performance summary
2. Strengths: specific subjects/skills doing well
3. Areas for improvement: specific subjects with concrete advice
4. Trend: improving/declining/stable with context
5. Action items for parent + student

Tone: Professional but warm. Honest without being discouraging.
Avoid jargon. Parents should understand everything."""

    result = call_llm(prompt, preferred_provider=preferred_provider)
    return {
        "report": result["content"],
        "provider_used": result["provider_used"],
        "model_used": result["model_used"],
        "analytics": analytics,
    }


def generate_intervention(db: Session, student_id: int, preferred_provider: str = None) -> dict:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise ValueError("Student not found")

    analytics = full_student_analytics(db, student_id)
    at_risk = identify_at_risk_students(db, student.classroom_id)
    risk_flags = [r for r in at_risk if r["student_id"] == student_id]

    notes = db.query(TeacherNote).filter(TeacherNote.student_id == student_id).all()
    notes_text = "; ".join([n.content for n in notes]) if notes else "No teacher notes."

    prompt = f"""Suggest specific intervention strategies for this at-risk student.

Student profile:
{json.dumps(analytics)}

Risk factors identified:
{json.dumps(risk_flags[0]['criteria_triggered'] if risk_flags else ['No specific risk flags'])}

Teacher notes:
{notes_text}

Suggest 3 specific, actionable interventions:
1. Immediate action (this week)
2. Short-term plan (next 4 weeks)
3. Parent communication strategy

Be specific to the data. If Math is the weakness, suggest Math strategies.
Keep each suggestion under 50 words."""

    result = call_llm(prompt, preferred_provider=preferred_provider)
    return {
        "interventions": result["content"],
        "provider_used": result["provider_used"],
        "model_used": result["model_used"],
    }
