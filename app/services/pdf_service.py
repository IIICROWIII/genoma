from __future__ import annotations

import io
from typing import Any, Iterable, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


class PdfService:
    """
    Responsible for generating PDF reports for search results.
    """

    def build_search_report(
        self,
        query: str,
        search_type: str,
        results: Iterable[Any],
        external_trials: List[dict[str, Any]],
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()

        story: List[Any] = []

        # Title
        title = f"Genoma search report – {query} ({search_type})"
        story.append(Paragraph(title, styles["Title"]))
        story.append(Spacer(1, 0.25 * inch))

        # Local results
        story.append(Paragraph("Local database results", styles["Heading2"]))
        if results:
            for item in results:
                name = getattr(item, "name", getattr(item, "title", "Unnamed item"))
                full_name = getattr(item, "full_name", "")
                description = getattr(item, "description", "")

                text_parts = [f"<b>{name}</b>"]
                if full_name:
                    text_parts.append(f" – {full_name}")
                if description:
                    text_parts.append(f"<br/>{description}")

                story.append(Paragraph("".join(text_parts), styles["Normal"]))
                story.append(Spacer(1, 0.1 * inch))
        else:
            story.append(Paragraph("No local results found.", styles["Italic"]))

        story.append(Spacer(1, 0.3 * inch))

        # External trials
        story.append(Paragraph("External clinical trials", styles["Heading2"]))
        if external_trials:
            for trial in external_trials:
                title_text = trial.get("title", "Unknown trial")
                identifier = trial.get("identifier", "N/A")
                condition = trial.get("condition", "N/A")
                status = trial.get("status", "N/A")
                phase = trial.get("phase", "N/A")

                text = (
                    f"<b>{title_text}</b><br/>"
                    f"ID: {identifier}<br/>"
                    f"Condition: {condition}<br/>"
                    f"Status: {status} | Phase: {phase}"
                )
                story.append(Paragraph(text, styles["Normal"]))
                story.append(Spacer(1, 0.15 * inch))
        else:
            story.append(Paragraph("No external trials available.", styles["Italic"]))

        doc.build(story)
        pdf_value = buffer.getvalue()
        buffer.close()
        return pdf_value
