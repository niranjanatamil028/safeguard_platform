"""
utils/resume_builder.py
─────────────────────────────────────────────────────────────────
ATS-Friendly Resume Builder

Generates a clean, black & white, single-column PDF resume
that is fully parsable by Applicant Tracking Systems.

Design principles followed:
  • Single-column layout (no tables, no columns)
  • Standard fonts only (Helvetica / Arial family)
  • No images, no graphics, no colour
  • Clear section headings in ALL CAPS
  • Bullet points using hyphens (safe across ATS)
  • Contact info in the document body (not header/footer)
  • Consistent date formatting (MMM YYYY)

Uses ReportLab for PDF generation.
─────────────────────────────────────────────────────────────────
"""

from typing import Dict, Any, List
import os


class ResumeBuilder:
    """
    Builds an ATS-optimised PDF resume from structured data.
    """

    # ─────────────────────────────────────────
    #  CONSTANTS  (typography & layout)
    # ─────────────────────────────────────────

    PAGE_WIDTH   = 612   # US Letter width in points
    PAGE_HEIGHT  = 792   # US Letter height in points
    MARGIN       = 54    # ~0.75 inch
    LINE_HEIGHT  = 14
    SECTION_GAP  = 10

    # ─────────────────────────────────────────
    #  PUBLIC METHOD
    # ─────────────────────────────────────────

    def build(self, data: Dict[str, Any], output_path: str) -> str:
        """
        Args:
            data: Dict with keys: name, email, phone, linkedin (opt),
                  summary (opt), skills (list), education (list of dicts),
                  experience (list of dicts), certifications (list, opt),
                  projects (list of dicts, opt)
            output_path: Where to save the PDF.
        Returns:
            output_path on success.
        """
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, HRFlowable, ListFlowable, ListItem
            )
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.lib.enums import TA_LEFT, TA_CENTER

            doc = SimpleDocTemplate(
                output_path,
                pagesize=letter,
                rightMargin=0.75 * inch,
                leftMargin=0.75 * inch,
                topMargin=0.75 * inch,
                bottomMargin=0.75 * inch,
            )

            # ── Define styles ──
            styles = getSampleStyleSheet()

            name_style = ParagraphStyle(
                'NameStyle',
                fontName='Helvetica-Bold',
                fontSize=20,
                leading=24,
                alignment=TA_CENTER,
                spaceAfter=4,
                textColor=colors.black,
            )
            contact_style = ParagraphStyle(
                'ContactStyle',
                fontName='Helvetica',
                fontSize=10,
                leading=14,
                alignment=TA_CENTER,
                spaceAfter=6,
            )
            section_style = ParagraphStyle(
                'SectionStyle',
                fontName='Helvetica-Bold',
                fontSize=11,
                leading=14,
                spaceAfter=4,
                spaceBefore=8,
                textColor=colors.black,
            )
            body_style = ParagraphStyle(
                'BodyStyle',
                fontName='Helvetica',
                fontSize=10,
                leading=14,
                spaceAfter=2,
            )
            bold_body = ParagraphStyle(
                'BoldBody',
                fontName='Helvetica-Bold',
                fontSize=10,
                leading=14,
                spaceAfter=1,
            )
            italic_body = ParagraphStyle(
                'ItalicBody',
                fontName='Helvetica-Oblique',
                fontSize=10,
                leading=14,
                spaceAfter=2,
            )

            story = []  # Collect all flowables

            # ══════════════════════════════════════
            #  HEADER — Name & Contact
            # ══════════════════════════════════════
            story.append(Paragraph(data['name'].upper(), name_style))

            contact_parts = [data['email'], data['phone']]
            if data.get('linkedin'):
                contact_parts.append(data['linkedin'])
            if data.get('location'):
                contact_parts.append(data['location'])
            story.append(Paragraph(' | '.join(contact_parts), contact_style))
            story.append(HRFlowable(width='100%', thickness=1.2, color=colors.black))
            story.append(Spacer(1, 4))

            # ══════════════════════════════════════
            #  SUMMARY  (optional)
            # ══════════════════════════════════════
            if data.get('summary'):
                story.append(Paragraph('PROFESSIONAL SUMMARY', section_style))
                story.append(HRFlowable(width='100%', thickness=0.5, color=colors.grey))
                story.append(Spacer(1, 4))
                story.append(Paragraph(data['summary'], body_style))
                story.append(Spacer(1, self.SECTION_GAP))

            # ══════════════════════════════════════
            #  SKILLS
            # ══════════════════════════════════════
            if data.get('skills'):
                story.append(Paragraph('SKILLS', section_style))
                story.append(HRFlowable(width='100%', thickness=0.5, color=colors.grey))
                story.append(Spacer(1, 4))

                skills = data['skills']
                if isinstance(skills, str):
                    # Comma-separated string
                    skills = [s.strip() for s in skills.split(',')]

                # Group skills into rows of 4 for readability (plain text, not table)
                chunks = [skills[i:i+4] for i in range(0, len(skills), 4)]
                for chunk in chunks:
                    story.append(Paragraph('  •  '.join(chunk), body_style))
                story.append(Spacer(1, self.SECTION_GAP))

            # ══════════════════════════════════════
            #  WORK EXPERIENCE
            # ══════════════════════════════════════
            if data.get('experience'):
                story.append(Paragraph('WORK EXPERIENCE', section_style))
                story.append(HRFlowable(width='100%', thickness=0.5, color=colors.grey))
                story.append(Spacer(1, 4))

                for job in data['experience']:
                    # Job title + company (bold)
                    title_line = f"{job.get('title', '')}  —  {job.get('company', '')}"
                    story.append(Paragraph(title_line, bold_body))
                    # Date + location (italic)
                    date_line = job.get('dates', '')
                    if job.get('location'):
                        date_line += f"  |  {job['location']}"
                    story.append(Paragraph(date_line, italic_body))
                    # Bullet responsibilities
                    responsibilities = job.get('responsibilities', [])
                    if isinstance(responsibilities, str):
                        responsibilities = [r.strip() for r in responsibilities.split('\n') if r.strip()]
                    for resp in responsibilities:
                        story.append(Paragraph(f'- {resp}', body_style))
                    story.append(Spacer(1, 6))

                story.append(Spacer(1, self.SECTION_GAP - 6))

            # ══════════════════════════════════════
            #  EDUCATION
            # ══════════════════════════════════════
            if data.get('education'):
                story.append(Paragraph('EDUCATION', section_style))
                story.append(HRFlowable(width='100%', thickness=0.5, color=colors.grey))
                story.append(Spacer(1, 4))

                for edu in data['education']:
                    degree_line = f"{edu.get('degree', '')}  —  {edu.get('institution', '')}"
                    story.append(Paragraph(degree_line, bold_body))
                    meta_parts = []
                    if edu.get('year'):
                        meta_parts.append(edu['year'])
                    if edu.get('gpa'):
                        meta_parts.append(f"GPA: {edu['gpa']}")
                    if meta_parts:
                        story.append(Paragraph('  |  '.join(meta_parts), italic_body))
                    story.append(Spacer(1, 4))

                story.append(Spacer(1, self.SECTION_GAP - 4))

            # ══════════════════════════════════════
            #  CERTIFICATIONS  (optional)
            # ══════════════════════════════════════
            if data.get('certifications'):
                story.append(Paragraph('CERTIFICATIONS', section_style))
                story.append(HRFlowable(width='100%', thickness=0.5, color=colors.grey))
                story.append(Spacer(1, 4))
                for cert in data['certifications']:
                    if isinstance(cert, str):
                        story.append(Paragraph(f'- {cert}', body_style))
                    elif isinstance(cert, dict):
                        line = cert.get('name', '')
                        if cert.get('issuer'):
                            line += f"  |  {cert['issuer']}"
                        if cert.get('year'):
                            line += f"  |  {cert['year']}"
                        story.append(Paragraph(f'- {line}', body_style))
                story.append(Spacer(1, self.SECTION_GAP))

            # ══════════════════════════════════════
            #  PROJECTS  (optional)
            # ══════════════════════════════════════
            if data.get('projects'):
                story.append(Paragraph('PROJECTS', section_style))
                story.append(HRFlowable(width='100%', thickness=0.5, color=colors.grey))
                story.append(Spacer(1, 4))
                for proj in data['projects']:
                    story.append(Paragraph(proj.get('name', ''), bold_body))
                    if proj.get('description'):
                        story.append(Paragraph(f"- {proj['description']}", body_style))
                    if proj.get('tech'):
                        story.append(Paragraph(f"  Tech: {proj['tech']}", italic_body))
                    story.append(Spacer(1, 4))

            # ── Build PDF ──
            doc.build(story)
            return output_path

        except ImportError:
            # If ReportLab is not installed, fall back to a plain-text file
            return self._build_text_fallback(data, output_path)

    # ─────────────────────────────────────────
    #  FALLBACK (if ReportLab missing)
    # ─────────────────────────────────────────

    def _build_text_fallback(self, data: Dict, output_path: str) -> str:
        """Creates a plain .txt resume when ReportLab is unavailable."""
        txt_path = output_path.replace('.pdf', '.txt')
        lines = []
        lines.append(data['name'].upper())
        lines.append(f"{data['email']}  |  {data['phone']}")
        lines.append('=' * 60)

        if data.get('summary'):
            lines.append('\nPROFESSIONAL SUMMARY')
            lines.append('-' * 30)
            lines.append(data['summary'])

        if data.get('skills'):
            lines.append('\nSKILLS')
            lines.append('-' * 30)
            skills = data['skills'] if isinstance(data['skills'], list) else [s.strip() for s in data['skills'].split(',')]
            lines.append(', '.join(skills))

        if data.get('experience'):
            lines.append('\nWORK EXPERIENCE')
            lines.append('-' * 30)
            for job in data['experience']:
                lines.append(f"\n{job.get('title')}  —  {job.get('company')}")
                lines.append(job.get('dates', ''))
                for resp in (job.get('responsibilities') or []):
                    lines.append(f'  - {resp}')

        if data.get('education'):
            lines.append('\nEDUCATION')
            lines.append('-' * 30)
            for edu in data['education']:
                lines.append(f"{edu.get('degree')}  —  {edu.get('institution')}  ({edu.get('year', '')})")

        with open(txt_path, 'w') as f:
            f.write('\n'.join(lines))
        return txt_path
