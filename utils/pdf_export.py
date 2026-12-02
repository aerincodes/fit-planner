"""
utils/pdf_export.py
===================
Author: Aryan Harpal

Builds a downloadable PDF of a saved workout plan using ReportLab.

build_plan_pdf(user_name, record, data) -> io.BytesIO
    record : the WorkoutHistory row (for date, goal, id)
    data   : dict with "inputs", "plan", "diet", "tips", "bmi", "bmi_category"
"""
from io import BytesIO
from xml.sax.saxutils import escape            # makes text safe for ReportLab

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle, KeepTogether)

BRAND = colors.HexColor("#6c5ce7")      # purple used for headings
ACCENT = colors.HexColor("#00b894")     # green used for highlights
LIGHT = colors.HexColor("#f1f0ff")      # table stripe colour


def _styles():
    """Create the paragraph styles used in the document."""
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("t", parent=base["Title"], textColor=BRAND,
                                fontSize=22, spaceAfter=4),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], textColor=BRAND,
                             spaceBefore=12, spaceAfter=6),
        "h3": ParagraphStyle("h3", parent=base["Heading3"], textColor=colors.HexColor("#2d3436"),
                             spaceBefore=8, spaceAfter=3),
        "body": ParagraphStyle("b", parent=base["BodyText"], fontSize=10, leading=14),
        "small": ParagraphStyle("s", parent=base["BodyText"], fontSize=8.5,
                                leading=11, textColor=colors.grey),
        "cell": ParagraphStyle("c", parent=base["BodyText"], fontSize=9, leading=11),
    }


def _table(rows, col_widths, header=True):
    """Return a nicely striped table."""
    table = Table(rows, colWidths=col_widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d0cde8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), BRAND),
                  ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                  ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                  ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT])]
    table.setStyle(TableStyle(style))
    return table


def _footer(canvas, doc):
    """Draw page number and disclaimer at the bottom of every page."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.1 * cm,
                      "FitPlanner by Aryan Harpal - general fitness guidance, not medical advice.")
    canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {doc.page}")
    canvas.restoreState()


def build_plan_pdf(user_name, record, data):
    """Create the PDF in memory and return it as a BytesIO buffer."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=2 * cm,
                            rightMargin=2 * cm, topMargin=1.8 * cm,
                            bottomMargin=1.8 * cm,
                            title="FitPlanner Workout Plan",
                            author="Aryan Harpal")
    s = _styles()
    story = []
    inputs = data["inputs"]

    # ----- Title block -----
    story.append(Paragraph("FitPlanner - Personal Workout Plan", s["title"]))
    story.append(Paragraph(
        f"Prepared for <b>{escape(user_name)}</b> on "
        f"{record.created_at.strftime('%d %b %Y')}", s["body"]))
    story.append(Spacer(1, 8))

    # ----- Profile summary table -----
    summary = [
        ["Goal", data["goal_label"], "BMI", f"{data['bmi']} ({data['bmi_category']})"],
        ["Level", inputs["level"].title(), "Location", inputs["location"].title()],
        ["Age / Gender", f"{inputs['age']} / {inputs['gender'].title()}",
         "Height / Weight", f"{inputs['height_cm']} cm / {inputs['weight_kg']} kg"],
        ["Days per week", str(inputs["days_per_week"]), "Diet",
         inputs["diet"].replace("_", "-").title()],
    ]
    story.append(_table(summary, [3 * cm, 5.5 * cm, 3.2 * cm, 5.3 * cm], header=False))

    # ----- Weekly plan -----
    story.append(Paragraph("Weekly Workout Plan", s["h2"]))
    for day in data["plan"]:
        block = [Paragraph(f"{day['weekday']} - {escape(day['title'])}", s["h3"]),
                 Paragraph(escape(day["focus"]), s["small"])]
        if day["rest_day"]:
            block.append(Paragraph("Rest and recover. A light walk is welcome.",
                                   s["body"]))
        else:
            rows = [["Exercise", "Sets", "Reps / Time", "Rest"]]
            for ex in day["exercises"]:
                rows.append([Paragraph(escape(ex["name"]), s["cell"]), str(ex["sets"]),
                             Paragraph(escape(str(ex["reps"])), s["cell"]),
                             Paragraph(escape(str(ex["rest"])), s["cell"])])
            block.append(Paragraph(f"<b>Warm-up:</b> {escape(day['warmup'])}", s["small"]))
            block.append(_table(rows, [7.4 * cm, 1.6 * cm, 4.2 * cm, 2.8 * cm]))
            block.append(Paragraph(f"<b>Cool-down:</b> {escape(day['cooldown'])}", s["small"]))
        story.append(KeepTogether(block))

    # ----- 4-week progression -----
    story.append(Paragraph("4-Week Progression Guide", s["h2"]))
    for line in data["progression"]:
        story.append(Paragraph("&bull; " + escape(line), s["body"]))

    # ----- Diet -----
    diet = data["diet"]
    story.append(Paragraph("Diet Recommendations", s["h2"]))
    macros = [["Daily calories", "Protein", "Carbs", "Fat", "Water"],
              [f"{diet['target_calories']} kcal", f"{diet['protein_g']} g",
               f"{diet['carbs_g']} g", f"{diet['fat_g']} g",
               f"{diet['water_litres']} L"]]
    story.append(_table(macros, [3.8 * cm] * 5))
    story.append(Spacer(1, 6))
    meal_rows = [["Meal", "Suggestion"]]
    for m in diet["meals"]:
        meal_rows.append([m["meal"], Paragraph(escape(m["suggestion"]), s["cell"])])
    story.append(_table(meal_rows, [4 * cm, 13 * cm]))
    story.append(Spacer(1, 4))
    for tip in diet["tips"]:
        story.append(Paragraph("&bull; " + escape(tip), s["body"]))

    # ----- Health tips -----
    story.append(Paragraph("Health Tips", s["h2"]))
    for tip in data["tips"]:
        story.append(Paragraph("&bull; " + escape(tip), s["body"]))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    buffer.seek(0)
    return buffer
