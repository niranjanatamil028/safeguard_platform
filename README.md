# ⬡ SafeGuard Platform

A comprehensive Flask web platform with three AI-powered tools:

1. **Phishing & Fake Profile Detector** — URL/social media link analysis
2. **ATS Resume Checker** — PDF/DOCX resume compatibility scoring
3. **ATS Resume Builder** — Generate machine-readable PDF resumes

---

## 📁 Project Structure

```
safeguard_platform/
│
├── app.py                          # Flask application entry point
├── requirements.txt                # Python dependencies
│
├── utils/
│   ├── __init__.py
│   ├── phishing_detector.py        # Hybrid ML + rule-based phishing engine
│   ├── ats_checker.py              # Resume ATS compatibility analyser
│   └── resume_builder.py           # ATS-safe PDF resume generator
│
├── templates/
│   ├── index.html                  # Landing page
│   ├── phishing.html               # Phishing detector UI
│   ├── ats_checker.html            # ATS checker UI
│   └── resume_builder.html         # Resume builder form UI
│
├── static/
│   ├── css/
│   │   └── main.css               # Dark industrial design system
│   ├── js/
│   │   ├── main.js                # Shared nav utilities
│   │   ├── phishing.js            # Phishing detector frontend logic
│   │   ├── ats_checker.js         # ATS checker frontend logic
│   │   └── resume_builder.js      # Resume builder dynamic form
│   └── uploads/                   # Temp file storage (auto-created)
│
├── ml_models/                      # (Future) Trained model .pkl files
│
└── tests/
    └── test_cases.py               # 20 phishing test cases + ATS data
```

---

## 🛠 Technology Stack

| Layer | Technology | Reason |
|-------|-----------|--------|
| **Backend** | Flask 3.x | Lightweight, Python-native, easy routing |
| **PDF Parsing** | pdfplumber + PyPDF2 | Best text + table extraction |
| **DOCX Parsing** | python-docx | Native .docx support |
| **PDF Generation** | ReportLab | Fine-grained ATS-safe layout control |
| **ML (future)** | scikit-learn (Random Forest) | Fast, interpretable, low-latency |
| **Frontend** | Vanilla HTML/CSS/JS | Zero framework overhead, fast load |
| **Fonts** | Space Mono + DM Sans | Technical/professional pairing |
| **WSGI (prod)** | Gunicorn | Battle-tested Python WSGI server |

---

## 🚀 Quick Start

### 1. Clone / set up

```bash
git clone <your-repo-url>
cd safeguard_platform
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the development server

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

### 5. Run tests

```bash
python tests/test_cases.py
```

Expected: **20 passed, 0 failed**

---

## 🔌 API Reference

### POST `/api/detect-phishing`

Analyse a URL for phishing signals.

**Request:**
```json
{ "url": "http://paypa1-secure.tk/login" }
```

**Response:**
```json
{
  "url": "http://paypa1-secure.tk/login",
  "score": 60,
  "label": "Dangerous",
  "color": "red",
  "features": {
    "brand_impersonation": 90,
    "suspicious_tld": 85,
    "typosquatting": 90,
    ...
  },
  "warnings": [
    "⚠ Brand name detected in URL but domain does not match the real brand.",
    "⚠ TLD is commonly associated with free or abusive registrations."
  ],
  "recommendations": [
    "🚫 Do NOT visit or interact with this URL.",
    "🚫 Report this URL to Google Safe Browsing."
  ]
}
```

---

### POST `/api/check-ats`

Upload a PDF or DOCX resume for ATS scoring.

**Request:** `multipart/form-data` with field `resume` (file)

**Response:**
```json
{
  "score": 82,
  "grade": "B",
  "passed": ["✅ Text is extractable", "✅ Email address detected", ...],
  "issues": ["❌ No LinkedIn URL found", ...],
  "fixes":  ["Add your LinkedIn profile URL to the contact section."],
  "details": {
    "contact": { "email": true, "phone": true, "linkedin": false },
    "sections": { "found": ["experience","education","skills"], "missing": ["summary"] },
    "word_count": 487
  }
}
```

---

### POST `/api/build-resume`

Generate an ATS-safe PDF resume.

**Request:**
```json
{
  "name": "Priya Sharma",
  "email": "priya@example.com",
  "phone": "+91 98765 43210",
  "location": "Chennai, India",
  "linkedin": "linkedin.com/in/priyasharma",
  "summary": "Experienced software engineer...",
  "skills": ["Python", "Flask", "SQL", "Docker"],
  "experience": [
    {
      "title": "Software Engineer",
      "company": "TechNova",
      "dates": "Jan 2022 – Present",
      "location": "Chennai",
      "responsibilities": [
        "Built REST APIs serving 500K+ daily requests.",
        "Reduced load time by 40% via caching."
      ]
    }
  ],
  "education": [
    {
      "degree": "B.E. Computer Science",
      "institution": "Anna University",
      "year": "2021",
      "gpa": "8.7/10"
    }
  ],
  "certifications": [
    { "name": "AWS SAA", "issuer": "Amazon", "year": "2023" }
  ],
  "projects": [
    {
      "name": "SafeGuard Platform",
      "description": "Phishing + ATS tool built with Flask.",
      "tech": "Python, Flask, ReportLab"
    }
  ]
}
```

**Response:** PDF file download (`ATS_Resume.pdf`)

---

## 🧠 Phishing Detection — How It Works

The detector uses **13 rule-based features** combined with a weighted scoring engine:

| Feature | What It Checks |
|---------|---------------|
| URL Length | Very long URLs hide the real domain |
| Shannon Entropy | Random-looking character distribution |
| Digit Ratio | Numbers replacing letters (paypa1) |
| Special Characters | `@` in URL, excessive dashes |
| Suspicious TLD | `.tk`, `.ml`, `.xyz`, `.loan`, etc. |
| IP-Based URL | `http://192.168.1.1/login` |
| Brand Impersonation | Brand keyword ≠ real brand domain |
| Typosquatting | Character substitution patterns |
| Subdomain Depth | >3 levels of nesting |
| Path Keywords | login, verify, account, confirm |
| Social Media Check | Real vs impersonated social domains |
| HTTPS Mismatch | HTTP instead of HTTPS |
| URL Shorteners | bit.ly, tinyurl, etc. |

**Multi-signal escalation:** When ≥2 high-severity features fire together (e.g., brand impersonation + suspicious TLD), the score is automatically elevated to the Dangerous threshold.

**Future ML upgrade:** Train a Random Forest on the [PhishTank](https://phishtank.org/) + [OpenPhish](https://openphish.com/) datasets using these same features as inputs. Save the model with `joblib` and load it in `PhishingDetector.__init__()`.

---

## 📋 ATS Checker — Scoring Breakdown

| Criterion | Weight | Pass Condition |
|-----------|--------|----------------|
| Text Extractable | 20 | >100 chars extracted from file |
| Contact Info | 15 | Email (7) + Phone (5) + LinkedIn (3) |
| Required Sections | 25 | Experience, Education, Skills, Summary, Contact |
| No Tables/Columns | 10 | No table tags or tab-separated layouts |
| No Images | 10 | No embedded photos or logos |
| Appropriate Length | 10 | 300–1200 words |
| Bullet Points | 5 | ≥5 bullet characters found |
| No Header/Footer | 5 | Critical info in body, not doc header |

**Grades:** A (90–100) • B (75–89) • C (60–74) • D (45–59) • F (<45)

---

## 🌐 Deployment Options

### Option 1: Render (Recommended for beginners — free tier available)

```bash
# Add a Procfile
echo "web: gunicorn app:app" > Procfile

# Push to GitHub, then connect repo at render.com
# Set build command: pip install -r requirements.txt
# Set start command: gunicorn app:app
```

### Option 2: Railway

```bash
# railway.app → New Project → Deploy from GitHub
# Automatically detects Flask + requirements.txt
```

### Option 3: AWS EC2 + Nginx (Production)

```bash
# On EC2 Ubuntu instance:
sudo apt update && sudo apt install python3-pip nginx -y
pip3 install -r requirements.txt
gunicorn --workers 4 --bind 0.0.0.0:8000 app:app &

# Nginx reverse proxy config (/etc/nginx/sites-available/safeguard):
# server {
#   listen 80;
#   location / { proxy_pass http://127.0.0.1:8000; }
# }
```

### Option 4: Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

```bash
docker build -t safeguard .
docker run -p 5000:5000 safeguard
```

### Option 5: Google Cloud Run (Serverless)

```bash
gcloud run deploy safeguard \
  --source . \
  --platform managed \
  --region asia-south1 \
  --allow-unauthenticated
```

---

## 🔮 Future Enhancements

- **VirusTotal API integration** — cross-reference URLs against 70+ AV engines
- **WHOIS lookups** — detect newly registered domains (high phishing signal)
- **ML model** — train Random Forest on PhishTank dataset for higher accuracy
- **User accounts** — save scan history and resume versions
- **Job description ATS match** — paste a JD and get keyword match score
- **LinkedIn profile scraping** — detect fake profiles via follower/post ratios
- **Email header analyser** — detect phishing emails by SPF/DKIM/DMARC

---

## 📄 License

MIT — free to use, modify, and deploy.
