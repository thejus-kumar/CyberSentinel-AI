
import json

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_pdf_report(
    investigation_id,
    investigation,
    report
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=55,
        bottomMargin=55
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = colors.HexColor(
        "#0F172A"
    )

    styles["Title"].alignment = TA_CENTER

    styles["Heading2"].textColor = colors.HexColor(
        "#087F8C"
    )

    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 15
    styles["BodyText"].splitLongWords = 1

    story = []

    def heading(text):

        story.append(
            Paragraph(
                escape(str(text)),
                styles["Heading2"]
            )
        )

    def paragraph(text):

        story.append(
            Paragraph(
                escape(str(text)).replace(
                    "\n", "<br/>"
                ),
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 6))

    def render_value(value, level=0):

        if isinstance(value, dict):

            for key, item in value.items():

                label = str(key).replace(
                    "_", " "
                ).title()

                if isinstance(item, (dict, list)):

                    paragraph(label + ":")
                    render_value(item, level + 1)

                else:

                    paragraph(
                        f"{label}: {item}"
                    )

        elif isinstance(value, list):

            if not value:

                paragraph("None recorded.")

            for index, item in enumerate(
                value, start=1
            ):

                if isinstance(item, (dict, list)):

                    paragraph(f"Item {index}")
                    render_value(item, level + 1)

                else:

                    paragraph(f"{index}. {item}")

        elif value is None:

            paragraph("Not available.")

        else:

            paragraph(value)

    story.append(
        Paragraph(
            "CyberSentinel AI",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            "Cyber Threat Intelligence Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 12))

    summary = report.get(
        "execution_summary", {}
    )

    metadata = [

        ["Field", "Details"],

        [
            "Investigation ID",
            str(investigation_id)
        ],

        [
            "Generated At",
            str(report.get("generated_at", "N/A"))
        ],

        [
            "Investigation Status",
            str(report.get(
                "investigation_status", "N/A"
            ))
        ],

        [
            "Verification Status",
            str(report.get(
                "verification_status",
                "PENDING_ANALYST_REVIEW"
            ))
        ],

        [
            "Planning Method",
            str(report.get(
                "planning_method", "N/A"
            ))
        ],

        [
            "Successful Tools",
            str(summary.get(
                "successful_steps", 0
            ))
        ],

        [
            "Failed Tools",
            str(summary.get(
                "failed_steps", 0
            ))
        ]
    ]

    formatted_rows = [

        [
            Paragraph(
                escape(str(cell)),
                styles["BodyText"]
            )

            for cell in row
        ]

        for row in metadata
    ]

    table = Table(
        formatted_rows,
        colWidths=[155, 350],
        repeatRows=1
    )

    table.setStyle(

        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#DCE8EF")
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#F1F5F9")
                ]
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#CBD5E1")
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                8
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                8
            )
        ])
    )

    story.append(table)
    story.append(Spacer(1, 16))

    sections = [

        (
            "1. Executive Summary",
            report.get("key_findings", [])
        ),

        (
            "2. Extracted Indicators",
            report.get("indicators", {})
        ),

        (
            "3. Investigated Targets",
            report.get("investigated_targets", [])
        ),

        (
            "4. Risk Assessment",
            report.get("risk_assessments", [])
        ),

        (
            "5. Investigation Plan",
            investigation.get("planned_steps", [])
        ),

        (
            "6. Technical Evidence",
            report.get("complete_evidence", [])
        ),

        (
            "7. Recommended Actions",
            report.get("recommended_actions", [])
        ),

        (
            "8. Analyst Verification",
            report.get(
                "analyst_review",
                "No analyst review recorded."
            )
        ),

        (
            "9. Investigation Limitations",
            report.get("limitations", [])
        )
    ]

    for title, content in sections:

        heading(title)
        render_value(content)
        story.append(Spacer(1, 8))

    heading("10. Report Classification")

    paragraph(
        "Generated by CyberSentinel AI, "
        "a cybersecurity research prototype. "
        "ML classifications and risk scores are "
        "preliminary and require analyst verification. "
        "This report is not an independent confirmation "
        "of malicious activity."
    )

    def page_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            40,
            30,
            "CyberSentinel AI | Prototype Investigation Report"
        )

        canvas.drawRightString(
            A4[0] - 40,
            30,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=page_footer,
        onLaterPages=page_footer
    )

    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes
