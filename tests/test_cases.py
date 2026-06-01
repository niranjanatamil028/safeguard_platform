"""
tests/test_cases.py
─────────────────────────────────────────────────────────────────
Test cases for all three SafeGuard modules.
Run with:  python -m pytest tests/test_cases.py -v
           OR: python tests/test_cases.py (standalone)
─────────────────────────────────────────────────────────────────
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.phishing_detector import PhishingDetector

detector = PhishingDetector()


# ══════════════════════════════════════════════════════
#  PHISHING DETECTOR TEST CASES
# ══════════════════════════════════════════════════════

PHISHING_TEST_CASES = [
    # (url, expected_label, description)

    # ── Clearly Safe ──
    ('https://www.google.com',                    'Safe',      'Google homepage'),
    ('https://www.linkedin.com/in/satyanadella',  'Safe',      'Real LinkedIn profile'),
    ('https://www.instagram.com/nasa',            'Safe',      'Real Instagram page'),
    ('https://www.amazon.in',                     'Safe',      'Amazon India'),
    ('https://github.com/openai',                 'Safe',      'Real GitHub org'),

    # ── Social Media Impersonation ──
    ('http://instagram-login-verify.com/account', 'Dangerous', 'Fake Instagram login page'),
    ('https://facebook-security.tk/verify',       'Dangerous', 'Fake Facebook security TK domain'),
    ('http://linkedin.support-login.com/signin',  'Dangerous', 'LinkedIn impersonation subdomain'),
    ('https://sharechat-reward.xyz/claim',        'Dangerous', 'Fake ShareChat reward page'),
    ('http://twitter-suspended.ml/unlock',        'Dangerous', 'Fake Twitter suspension phishing'),

    # ── Brand Impersonation ──
    ('http://paypa1-secure.com/login',            'Dangerous', 'PayPal typosquatting (1 instead of l)'),
    ('https://amazon-order-confirm.tk',           'Dangerous', 'Amazon fake confirmation TK domain'),
    ('http://microsoFt-update.top/download',      'Dangerous', 'Microsoft phishing with suspicious TLD'),
    ('https://apple-id-verify.click/signin',      'Dangerous', 'Apple ID phishing .click domain'),
    ('http://hdfc-bank-alert.loan/update',        'Dangerous', 'HDFC bank phishing .loan domain'),

    # ── IP-Based URLs ──
    ('http://192.168.1.105/paypal/login',         'Dangerous', 'IP-based URL with brand in path'),
    ('http://10.0.0.1/account/verify',            'Dangerous', 'Internal IP phishing simulation'),

    # ── Suspicious ──
    ('http://bit.ly/3xyz789',                     'Suspicious', 'URL shortener (destination unknown)'),
    ('https://secure-account-verify.com/login',   'Suspicious', 'Suspicious path keywords (no brand hit)'),

    # ── Excessive subdomain depth ──
    ('https://secure.login.paypal.user.attacker.com', 'Dangerous', 'Deep subdomain hiding real domain'),
]


def run_phishing_tests():
    print('\n' + '=' * 65)
    print('  PHISHING DETECTOR TEST RESULTS')
    print('=' * 65)

    passed = 0
    failed = 0

    for url, expected, description in PHISHING_TEST_CASES:
        result = detector.analyze(url)
        actual = result['label']
        score  = result['score']
        ok     = (actual == expected)

        status = '✅ PASS' if ok else '❌ FAIL'
        if ok:
            passed += 1
        else:
            failed += 1

        print(f'{status}  [{score:>3}/100] {description}')
        if not ok:
            print(f'         Expected: {expected}  |  Got: {actual}')
            print(f'         URL: {url}')
            if result['warnings']:
                for w in result['warnings'][:2]:
                    print(f'         {w}')
        print()

    print('─' * 65)
    print(f'Results: {passed} passed, {failed} failed out of {len(PHISHING_TEST_CASES)} tests')
    return failed == 0


# ══════════════════════════════════════════════════════
#  EXAMPLE RESUME DATA (for manual testing of builder)
# ══════════════════════════════════════════════════════

SAMPLE_RESUME_DATA = {
    "name": "Priya Sharma",
    "email": "priya.sharma@example.com",
    "phone": "+91 98765 43210",
    "location": "Chennai, Tamil Nadu, India",
    "linkedin": "linkedin.com/in/priyasharma",
    "summary": (
        "Results-driven Software Engineer with 4 years of experience "
        "building scalable web applications and data pipelines. "
        "Passionate about clean code, ML integration, and user-centric design."
    ),
    "skills": [
        "Python", "Flask", "Django", "REST APIs", "Machine Learning",
        "scikit-learn", "TensorFlow", "SQL", "PostgreSQL", "MongoDB",
        "React", "JavaScript", "Docker", "AWS", "Git", "Linux"
    ],
    "experience": [
        {
            "title": "Software Engineer",
            "company": "TechNova Solutions",
            "dates": "Jul 2022 – Present",
            "location": "Chennai, India",
            "responsibilities": [
                "Developed and maintained REST APIs serving 500K+ daily requests using Flask and PostgreSQL.",
                "Built an ML-based recommendation engine that increased user engagement by 28%.",
                "Reduced CI/CD pipeline time by 35% by introducing Docker containerisation and GitHub Actions.",
                "Mentored 3 junior developers and conducted weekly code reviews.",
            ]
        },
        {
            "title": "Junior Developer",
            "company": "DataVision Analytics",
            "dates": "Jun 2021 – Jun 2022",
            "location": "Bengaluru, India",
            "responsibilities": [
                "Created ETL pipelines to process 2M+ records daily from external APIs into a data warehouse.",
                "Automated reporting dashboards using Python and Tableau, saving 8 hours of manual work weekly.",
                "Collaborated with cross-functional teams in Agile sprints to deliver features on schedule.",
            ]
        }
    ],
    "education": [
        {
            "degree": "B.E. Computer Science and Engineering",
            "institution": "Anna University, Chennai",
            "year": "2021",
            "gpa": "8.7 / 10"
        }
    ],
    "certifications": [
        {"name": "AWS Certified Solutions Architect – Associate", "issuer": "Amazon Web Services", "year": "2023"},
        {"name": "TensorFlow Developer Certificate", "issuer": "Google", "year": "2022"},
    ],
    "projects": [
        {
            "name": "SafeGuard – Phishing & ATS Platform",
            "description": "Built a full-stack platform for phishing URL detection and ATS resume analysis using Flask, ML, and ReportLab.",
            "tech": "Python, Flask, scikit-learn, ReportLab, JavaScript"
        }
    ]
}


# ══════════════════════════════════════════════════════
#  ATS CHECKER CRITERIA EXPLANATION
# ══════════════════════════════════════════════════════

ATS_CRITERIA = """
ATS Checker evaluates resumes on 8 weighted criteria:

┌─────────────────────────────┬────────┬──────────────────────────────────────────┐
│ Criterion                   │ Weight │ What is checked                          │
├─────────────────────────────┼────────┼──────────────────────────────────────────┤
│ Text Extractable            │  20    │ Machine-readable text > 100 chars        │
│ Contact Information         │  15    │ Email + phone + LinkedIn present         │
│ Required Sections           │  25    │ Experience, Education, Skills, etc.      │
│ No Tables / Columns         │  10    │ No multi-column layout or table tags     │
│ No Embedded Images          │  10    │ No photos, icons, or graphical elements  │
│ Appropriate Length          │  10    │ 300–1200 words (1–2 pages)               │
│ Bullet Points Used          │   5    │ ≥5 bullet points in experience           │
│ No Header/Footer Content    │   5    │ Critical info not in doc header/footer   │
└─────────────────────────────┴────────┴──────────────────────────────────────────┘

Grading: A (90–100) | B (75–89) | C (60–74) | D (45–59) | F (<45)
"""


if __name__ == '__main__':
    success = run_phishing_tests()
    print(ATS_CRITERIA)
    print('\nSample Resume Data for Builder:')
    import json
    print(json.dumps(SAMPLE_RESUME_DATA, indent=2))
    sys.exit(0 if success else 1)
