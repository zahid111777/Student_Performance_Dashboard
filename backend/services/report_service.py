import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from sqlalchemy.orm import Session
from models.student import Student
from models.classroom import Classroom
from services.analytics_service import full_student_analytics, full_class_analytics
from services.at_risk_service import identify_at_risk_students


def generate_student_pdf(db: Session, student_id: int, report_text: str = None) -> bytes:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise ValueError("Student not found")

    analytics = full_student_analytics(db, student_id)
    classroom = db.query(Classroom).filter(Classroom.id == student.classroom_id).first()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=18, textColor=HexColor("#2563EB"))
    subtitle_style = ParagraphStyle("Subtitle", parent=styles["Normal"], fontSize=12, textColor=HexColor("#6B7280"))
    heading_style = ParagraphStyle("Heading", parent=styles["Heading2"], fontSize=14, textColor=HexColor("#1E40AF"))
    body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14)

    elements.append(Paragraph("Student Performance Report", title_style))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Student: {student.student_name}", subtitle_style))
    elements.append(Paragraph(f"Class: {classroom.name if classroom else 'N/A'}", subtitle_style))
    elements.append(Paragraph(f"Academic Year: {classroom.academic_year or 'N/A'}", subtitle_style))
    elements.append(Spacer(1, 20))

    # Summary stats
    elements.append(Paragraph("Performance Overview", heading_style))
    elements.append(Spacer(1, 8))
    summary_data = [
        ["Overall Average", f"{analytics['overall_average']}%"],
        ["Class Rank", f"{analytics['rank']} / {analytics['total_students']}"],
        ["Percentile", f"{analytics['percentile']}%"],
        ["Performance Tier", analytics['tier']],
    ]
    summary_table = Table(summary_data, colWidths=[2.5 * inch, 3 * inch])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), HexColor("#F1F5F9")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#E2E8F0")),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    # Subject breakdown
    if analytics.get("subject_profile"):
        elements.append(Paragraph("Subject Performance", heading_style))
        elements.append(Spacer(1, 8))
        subj_data = [["Subject", "Average %"]]
        for sp in analytics["subject_profile"]:
            subj_data.append([sp["subject"], f"{sp['average']}%"])
        subj_table = Table(subj_data, colWidths=[3 * inch, 2.5 * inch])
        subj_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HexColor("#2563EB")),
            ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#E2E8F0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#FFFFFF"), HexColor("#F8FAFC")]),
        ]))
        elements.append(subj_table)
        elements.append(Spacer(1, 20))

    # AI report text
    if report_text:
        elements.append(Paragraph("Detailed Report", heading_style))
        elements.append(Spacer(1, 8))
        for para in report_text.split("\n"):
            if para.strip():
                elements.append(Paragraph(para.strip(), body_style))
                elements.append(Spacer(1, 6))
        elements.append(Spacer(1, 20))

    doc.build(elements)
    return buffer.getvalue()


def generate_class_pdf(db: Session, classroom_id: int, summary_text: str = None) -> bytes:
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise ValueError("Classroom not found")

    analytics = full_class_analytics(db, classroom_id)
    at_risk = identify_at_risk_students(db, classroom_id)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=18, textColor=HexColor("#2563EB"))
    subtitle_style = ParagraphStyle("Subtitle", parent=styles["Normal"], fontSize=12, textColor=HexColor("#6B7280"))
    heading_style = ParagraphStyle("Heading", parent=styles["Heading2"], fontSize=14, textColor=HexColor("#1E40AF"))
    body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14)

    elements.append(Paragraph("Class Performance Report", title_style))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Class: {classroom.name}", subtitle_style))
    elements.append(Paragraph(f"Academic Year: {classroom.academic_year or 'N/A'}", subtitle_style))
    elements.append(Spacer(1, 20))

    elements.append(Paragraph("Class Overview", heading_style))
    elements.append(Spacer(1, 8))
    overview_data = [
        ["Total Students", str(analytics["student_count"])],
        ["Class Average", f"{analytics['class_average']}%"],
        ["Pass Rate", f"{analytics['pass_rate']}%"],
        ["At-Risk Students", str(len(at_risk))],
    ]
    overview_table = Table(overview_data, colWidths=[2.5 * inch, 3 * inch])
    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), HexColor("#F1F5F9")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#E2E8F0")),
    ]))
    elements.append(overview_table)
    elements.append(Spacer(1, 20))

    # Subject stats
    if analytics.get("subject_stats"):
        elements.append(Paragraph("Subject Performance", heading_style))
        elements.append(Spacer(1, 8))
        subj_data = [["Subject", "Mean", "Median", "Pass Rate"]]
        for subj, stats in analytics["subject_stats"].items():
            subj_data.append([subj, f"{stats['mean']}%", f"{stats['median']}%", f"{stats['pass_rate']}%"])
        subj_table = Table(subj_data, colWidths=[2 * inch, 1.5 * inch, 1.5 * inch, 1.5 * inch])
        subj_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HexColor("#2563EB")),
            ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#E2E8F0")),
        ]))
        elements.append(subj_table)
        elements.append(Spacer(1, 20))

    # At-risk students
    if at_risk:
        elements.append(Paragraph("At-Risk Students", heading_style))
        elements.append(Spacer(1, 8))
        risk_data = [["Student", "Risk Level", "Average", "Issues"]]
        for r in at_risk:
            risk_data.append([
                r["student_name"], r["risk_level"],
                f"{r['current_average']}%",
                ", ".join(r["criteria_triggered"][:2]),
            ])
        risk_table = Table(risk_data, colWidths=[1.5 * inch, 1 * inch, 1 * inch, 3 * inch])
        risk_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HexColor("#EF4444")),
            ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#E2E8F0")),
        ]))
        elements.append(risk_table)
        elements.append(Spacer(1, 20))

    # Summary text
    if summary_text:
        elements.append(Paragraph("AI Summary", heading_style))
        elements.append(Spacer(1, 8))
        for para in summary_text.split("\n"):
            if para.strip():
                elements.append(Paragraph(para.strip(), body_style))
                elements.append(Spacer(1, 6))

    doc.build(elements)
    return buffer.getvalue()
