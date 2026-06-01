/* static/js/ats_checker.js — ATS Resume Checker UI Logic */

let selectedFile = null;

// ── File selection via click ──
function handleFileSelect(event) {
  const file = event.target.files[0];
  if (file) setFile(file);
}

// ── Drag & drop support ──
document.addEventListener('DOMContentLoaded', () => {
  const dropzone = document.getElementById('dropzone');
  if (!dropzone) return;

  dropzone.addEventListener('dragover', e => {
    e.preventDefault();
    dropzone.classList.add('drag-over');
  });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag-over'));
  dropzone.addEventListener('drop', e => {
    e.preventDefault();
    dropzone.classList.remove('drag-over');
    const file = e.dataTransfer.files[0];
    if (file) setFile(file);
  });
});

function setFile(file) {
  const allowed = ['.pdf', '.docx'];
  const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase();
  if (!allowed.includes(ext)) {
    alert('Please upload a PDF or DOCX file.');
    return;
  }
  selectedFile = file;
  document.getElementById('fileName').style.display = 'block';
  document.getElementById('fileName').textContent = `📄 ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
  document.getElementById('checkBtn').style.display = 'inline-block';
  document.getElementById('result').style.display = 'none';
}

async function checkATS() {
  if (!selectedFile) { alert('Please select a file first.'); return; }

  document.getElementById('loader').style.display = 'block';
  document.getElementById('result').style.display = 'none';

  const formData = new FormData();
  formData.append('resume', selectedFile);

  try {
    const response = await fetch('/api/check-ats', { method: 'POST', body: formData });
    const data = await response.json();

    if (data.error) { alert(data.error); return; }
    renderATSResult(data);
  } catch (err) {
    alert('Server error. Please try again.');
    console.error(err);
  } finally {
    document.getElementById('loader').style.display = 'none';
  }
}

function renderATSResult(data) {
  const resultDiv = document.getElementById('result');
  resultDiv.style.display = 'block';

  // ── Score ring animation ──
  const circumference = 339.3;
  const offset = circumference - (data.score / 100) * circumference;
  document.getElementById('ringFill').style.strokeDashoffset = offset;

  // Ring color based on grade
  const ringColors = { A: '#00e5a0', B: '#4d9fff', C: '#ffb347', D: '#ff8c00', F: '#ff4d6d' };
  document.getElementById('ringFill').style.stroke = ringColors[data.grade] || '#00e5a0';

  document.getElementById('scoreNum').textContent   = data.score;
  document.getElementById('scoreGrade').textContent = `Grade: ${data.grade}`;

  const descMap = {
    A: 'Excellent ATS compatibility. Your resume is well-optimised.',
    B: 'Good compatibility. Minor improvements recommended.',
    C: 'Moderate issues detected. Fix the items below before applying.',
    D: 'Significant ATS issues. Your resume may be filtered out.',
    F: 'Critical issues. ATS systems may not parse this resume at all.',
  };
  document.getElementById('scoreLabel').textContent = 'ATS Score';
  document.getElementById('scoreDesc').textContent  = descMap[data.grade] || '';

  // ── Passed ──
  const passedList = document.getElementById('passedList');
  passedList.innerHTML = '';
  (data.passed || []).forEach(p => {
    const li = document.createElement('li');
    li.textContent = p;
    passedList.appendChild(li);
  });

  // ── Issues ──
  const issuesList = document.getElementById('issuesList');
  issuesList.innerHTML = '';
  (data.issues || []).forEach(i => {
    const li = document.createElement('li');
    li.textContent = i;
    issuesList.appendChild(li);
  });
  if ((data.issues || []).length === 0) {
    issuesList.innerHTML = '<li style="color:var(--text-muted)">No issues found! 🎉</li>';
  }

  // ── Fixes ──
  const fixList = document.getElementById('fixList');
  fixList.innerHTML = '';
  (data.fixes || []).forEach(f => {
    const li = document.createElement('li');
    li.textContent = f;
    fixList.appendChild(li);
  });
  if ((data.fixes || []).length === 0) {
    fixList.innerHTML = '<li style="color:var(--text-muted)">Nothing to fix — great resume!</li>';
  }

  resultDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
}
