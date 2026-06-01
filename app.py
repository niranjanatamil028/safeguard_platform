"""
SafeGuard Platform - Main Flask Application
Handles: Phishing Detection, ATS Resume Checker, ATS Resume Builder
"""

from flask import Flask, render_template, request, jsonify, send_file
import os

from utils.phishing_detector import PhishingDetector
from utils.ats_checker import ATSChecker
from utils.resume_builder import ResumeBuilder

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB limit

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize utility classes
phishing_detector = PhishingDetector()
ats_checker = ATSChecker()
resume_builder = ResumeBuilder()


# ─────────────────────────────────────────────
#  MAIN ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def index():
    """Landing page with all three tools."""
    return render_template('index.html')


@app.route('/phishing-detector')
def phishing_page():
    return render_template('phishing.html')


@app.route('/ats-checker')
def ats_checker_page():
    return render_template('ats_checker.html')


@app.route('/resume-builder')
def resume_builder_page():
    return render_template('resume_builder.html')


# ─────────────────────────────────────────────
#  API ENDPOINTS
# ─────────────────────────────────────────────

@app.route('/api/detect-phishing', methods=['POST'])
def detect_phishing():
    """
    Accepts a URL or social media profile link.
    Returns: risk score, label, feature breakdown.
    """
    data = request.get_json()
    url = data.get('url', '').strip()

    if not url:
        return jsonify({'error': 'No URL provided'}), 400

    result = phishing_detector.analyze(url)
    return jsonify(result)


@app.route('/api/check-ats', methods=['POST'])
def check_ats():
    """
    Accepts a PDF or DOCX resume file.
    Returns: ATS score, issues found, fix instructions.
    """
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    # Save file temporarily
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    # Determine file type and analyze
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ['.pdf', '.docx']:
        return jsonify({'error': 'Only PDF and DOCX files are supported'}), 400

    result = ats_checker.analyze(filepath, ext)

    # Clean up uploaded file
    os.remove(filepath)
    return jsonify(result)


@app.route('/api/build-resume', methods=['POST'])
def build_resume():
    """
    Accepts structured resume data (JSON).
    Returns: ATS-friendly PDF resume for download.
    """
    data = request.get_json()

    required = ['name', 'email', 'phone', 'skills', 'education', 'experience']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400

    output_path = os.path.join(app.config['UPLOAD_FOLDER'], 'generated_resume.pdf')
    resume_builder.build(data, output_path)

    return send_file(output_path, as_attachment=True, download_name='ATS_Resume.pdf')


# ─────────────────────────────────────────────
#  RUN
# ─────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=5000)
