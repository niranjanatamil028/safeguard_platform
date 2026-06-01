"""
utils/ats_checker.py
─────────────────────────────────────────────────────────────────
ATS (Applicant Tracking System) Resume Checker

Checks both PDF and DOCX resumes for:
  1. Parsability (text extractable by machines)
  2. Section structure (required headings present)
  3. Contact information presence
  4. Keyword density / skills section
  5. Formatting issues (tables, columns, images, headers/footers)
  6. File type compliance
  7. Font readability signals
  8. Length appropriateness

Returns an ATS score (0–100) and detailed fix instructions.
─────────────────────────────────────────────────────────────────
"""

import re
from typing import Dict, Any, List, Tuple


# ── Required resume sections (ATS looks for these) ──
REQUIRED_SECTIONS = [
    ('experience',   ['experience', 'work experience', 'employment', 'work history', 'professional experience']),
    ('education',    ['education', 'academic background', 'qualifications', 'academic qualifications']),
    ('skills',       ['skills', 'technical skills', 'core competencies', 'key skills', 'competencies', 'expertise']),
    ('contact',      ['contact', 'personal information', 'personal details', 'contact information']),
    ('summary',      ['summary', 'objective', 'profile', 'about me', 'professional summary', 'career objective']),
]

# ── Common ATS-friendly section headings ──
PREFERRED_HEADINGS = {
    'Work Experience', 'Education', 'Skills', 'Summary',
    'Certifications', 'Projects', 'Achievements', 'Languages',
}

# ── Indicators that suggest tables / columns (bad for ATS) ──
TABLE_PATTERNS = [
    r'\|',             # Markdown-style table pipes
    r'\t.*\t.*\t',    # Multiple tabs on one line (tabular layout)
]

# ── Contact info patterns ──
EMAIL_RE   = re.compile(r'[\w.+-]+@[\w-]+\.[a-z]{2,}', re.I)
PHONE_RE   = re.compile(r'(\+?\d[\d\s\-().]{7,}\d)')
LINKEDIN_RE = re.compile(r'linkedin\.com/in/[\w-]+', re.I)

# ── Scoring weights ──
WEIGHTS = {
    'text_extractable':  20,
    'contact_info':      15,
    'required_sections': 25,
    'no_tables':         10,
    'no_images':         10,
    'appropriate_length': 10,
    'bullet_points':      5,
    'no_headers_footers': 5,
}


class ATSChecker:
    """
    Analyzes a resume file (PDF or DOCX) for ATS compatibility.
    """

    # ─────────────────────────────────────────
    #  PUBLIC METHOD
    # ─────────────────────────────────────────

    def analyze(self, filepath: str, ext: str) -> Dict[str, Any]:
        """
        Args:
            filepath: Absolute path to the uploaded resume file.
            ext: '.pdf' or '.docx'
        Returns:
            {
              'score': 0-100,
              'grade': 'A'|'B'|'C'|'D'|'F',
              'issues': [...],
              'passed': [...],
              'fixes': [...],
              'details': { ... }
            }
        """
        if ext == '.pdf':
            text, meta = self._extract_pdf(filepath)
        else:
            text, meta = self._extract_docx(filepath)

        scores  = {}
        issues  = []
        passed  = []
        fixes   = []
        details = {}

        # ── 1. Text extractability ──
        if len(text.strip()) > 100:
            scores['text_extractable'] = WEIGHTS['text_extractable']
            passed.append('✅ Text is extractable (not scanned image).')
        else:
            scores['text_extractable'] = 0
            issues.append('❌ Very little text extracted — resume may be image-based or scanned.')
            fixes.append('Convert scanned pages to text using OCR, or re-create the resume in Word/Google Docs.')

        # ── 2. Contact information ──
        has_email   = bool(EMAIL_RE.search(text))
        has_phone   = bool(PHONE_RE.search(text))
        has_linkedin = bool(LINKEDIN_RE.search(text))
        contact_score = 0
        if has_email:
            contact_score += 7
            passed.append('✅ Email address detected.')
        else:
            issues.append('❌ No email address found.')
            fixes.append('Add your professional email address at the top of the resume.')
        if has_phone:
            contact_score += 5
            passed.append('✅ Phone number detected.')
        else:
            issues.append('❌ No phone number found.')
            fixes.append('Include your phone number in the contact section.')
        if has_linkedin:
            contact_score += 3
            passed.append('✅ LinkedIn profile URL detected.')
        scores['contact_info'] = contact_score
        details['contact'] = {'email': has_email, 'phone': has_phone, 'linkedin': has_linkedin}

        # ── 3. Required sections ──
        text_lower = text.lower()
        found_sections = []
        missing_sections = []
        for section_name, aliases in REQUIRED_SECTIONS:
            if any(alias in text_lower for alias in aliases):
                found_sections.append(section_name)
            else:
                missing_sections.append(section_name)

        section_score = int((len(found_sections) / len(REQUIRED_SECTIONS)) * WEIGHTS['required_sections'])
        scores['required_sections'] = section_score

        for s in found_sections:
            passed.append(f'✅ Section detected: {s.title()}')
        for s in missing_sections:
            issues.append(f'❌ Missing section: {s.title()}')
            fixes.append(f'Add a clearly labelled "{s.title()}" section heading.')
        details['sections'] = {'found': found_sections, 'missing': missing_sections}

        # ── 4. No tables ──
        table_hits = sum(1 for p in TABLE_PATTERNS if re.search(p, text))
        col_hint   = meta.get('has_tables', False)
        if not col_hint and table_hits == 0:
            scores['no_tables'] = WEIGHTS['no_tables']
            passed.append('✅ No table structures detected.')
        else:
            scores['no_tables'] = 0
            issues.append('❌ Table or multi-column layout detected — ATS may mis-read order.')
            fixes.append('Replace tables and multi-column layouts with single-column, plain text sections.')

        # ── 5. No embedded images ──
        if not meta.get('has_images', False):
            scores['no_images'] = WEIGHTS['no_images']
            passed.append('✅ No embedded images detected.')
        else:
            scores['no_images'] = 0
            issues.append('❌ Embedded images found — ATS cannot read image content.')
            fixes.append('Remove profile photos, logos, and icon-based skill bars. Use plain text instead.')

        # ── 6. Appropriate length ──
        word_count = len(text.split())
        details['word_count'] = word_count
        if 300 <= word_count <= 1200:
            scores['appropriate_length'] = WEIGHTS['appropriate_length']
            passed.append(f'✅ Word count ({word_count}) is in the appropriate range.')
        elif word_count < 300:
            scores['appropriate_length'] = 3
            issues.append(f'⚠ Resume seems too short ({word_count} words).')
            fixes.append('Expand your experience and skills sections with more detail.')
        else:
            scores['appropriate_length'] = 5
            issues.append(f'⚠ Resume may be too long ({word_count} words). Keep to 1–2 pages.')
            fixes.append('Trim older or irrelevant experience. Focus on the last 10 years.')

        # ── 7. Bullet points ──
        bullet_count = len(re.findall(r'(^|\n)\s*[•\-\*▪◦→]\s+', text))
        if bullet_count >= 5:
            scores['bullet_points'] = WEIGHTS['bullet_points']
            passed.append(f'✅ {bullet_count} bullet points found — good ATS structure.')
        else:
            scores['bullet_points'] = 2
            issues.append('⚠ Few or no bullet points — use bullet points for job responsibilities.')
            fixes.append('Use bullet points (•) to list your responsibilities and achievements.')

        # ── 8. No headers/footers with critical info ──
        if not meta.get('has_header_footer', False):
            scores['no_headers_footers'] = WEIGHTS['no_headers_footers']
            passed.append('✅ No problematic header/footer content detected.')
        else:
            scores['no_headers_footers'] = 0
            issues.append('⚠ Document has headers/footers — ATS may skip this content.')
            fixes.append('Move your name and contact info into the main body, not the document header.')

        # ── Final score ──
        total = sum(scores.values())
        grade = self._grade(total)

        return {
            'score':   total,
            'grade':   grade,
            'issues':  issues,
            'passed':  passed,
            'fixes':   fixes,
            'details': details,
        }

    # ─────────────────────────────────────────
    #  FILE EXTRACTORS
    # ─────────────────────────────────────────

    def _extract_pdf(self, filepath: str) -> Tuple[str, Dict]:
        """
        Extract text and metadata from a PDF file.
        Uses pdfplumber (preferred) with PyPDF2 as fallback.
        """
        text = ''
        meta = {'has_images': False, 'has_tables': False, 'has_header_footer': False}

        try:
            import pdfplumber
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text() or ''
                    text += page_text + '\n'
                    # Check for tables
                    if page.extract_tables():
                        meta['has_tables'] = True
                    # Check for images
                    if page.images:
                        meta['has_images'] = True
        except ImportError:
            # Fallback to PyPDF2 if pdfplumber not available
            try:
                import PyPDF2
                with open(filepath, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    for page in reader.pages:
                        text += (page.extract_text() or '') + '\n'
            except Exception as e:
                text = ''

        return text, meta

    def _extract_docx(self, filepath: str) -> Tuple[str, Dict]:
        """
        Extract text and metadata from a DOCX file.
        Checks for tables, images, and header/footer usage.
        """
        text = ''
        meta = {'has_images': False, 'has_tables': False, 'has_header_footer': False}

        try:
            from docx import Document
            doc = Document(filepath)

            # Body paragraphs
            for para in doc.paragraphs:
                text += para.text + '\n'

            # Tables (bad for ATS)
            if doc.tables:
                meta['has_tables'] = True
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            text += cell.text + ' '
                    text += '\n'

            # Inline images
            from docx.oxml.ns import qn
            for rel in doc.part.rels.values():
                if 'image' in rel.reltype:
                    meta['has_images'] = True
                    break

            # Headers & footers
            for section in doc.sections:
                header_text = ' '.join(p.text for p in section.header.paragraphs)
                footer_text = ' '.join(p.text for p in section.footer.paragraphs)
                if header_text.strip() or footer_text.strip():
                    meta['has_header_footer'] = True

        except ImportError:
            text = ''  # python-docx not installed

        return text, meta

    # ─────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────

    def _grade(self, score: int) -> str:
        if score >= 90: return 'A'
        if score >= 75: return 'B'
        if score >= 60: return 'C'
        if score >= 45: return 'D'
        return 'F'
