/* static/js/phishing.js — Phishing Detector UI Logic */

function setExample(url) {
  document.getElementById('urlInput').value = url;
}

async function analyzeURL() {
  const url = document.getElementById('urlInput').value.trim();
  if (!url) {
    alert('Please enter a URL to analyse.');
    return;
  }

  // Show loader, hide result
  document.getElementById('loader').style.display = 'block';
  document.getElementById('result').style.display = 'none';

  try {
    const response = await fetch('/api/detect-phishing', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url }),
    });

    const data = await response.json();
    renderResult(data);
  } catch (err) {
    alert('Error communicating with the server. Please try again.');
    console.error(err);
  } finally {
    document.getElementById('loader').style.display = 'none';
  }
}

function renderResult(data) {
  const resultDiv = document.getElementById('result');
  resultDiv.style.display = 'block';

  // ── Risk badge & score ──
  const colorMap = { 'Safe': 'safe', 'Suspicious': 'suspicious', 'Dangerous': 'dangerous' };
  const badge = document.getElementById('riskBadge');
  badge.textContent = data.label;
  badge.className = `risk-badge ${colorMap[data.label] || 'safe'}`;
  document.getElementById('riskScore').textContent = data.score + ' / 100';

  // ── Header border color ──
  const headerColors = { Safe: '#00e5a0', Suspicious: '#ffb347', Dangerous: '#ff4d6d' };
  document.getElementById('resultHeader').style.borderColor = headerColors[data.label] || '#2a3040';

  // ── Feature breakdown ──
  const featureNames = {
    url_length:          'URL Length',
    entropy:             'URL Entropy',
    digit_ratio:         'Digit Ratio',
    special_chars:       'Special Chars',
    suspicious_tld:      'Suspicious TLD',
    ip_based:            'IP-Based URL',
    brand_impersonation: 'Brand Impersonation',
    typosquatting:       'Typosquatting',
    subdomain_depth:     'Subdomain Depth',
    path_keywords:       'Path Keywords',
    social_media:        'Social Media',
    https_mismatch:      'HTTP (no HTTPS)',
    shortener:           'URL Shortener',
  };

  const grid = document.getElementById('featuresGrid');
  grid.innerHTML = '';

  Object.entries(data.features).forEach(([key, val]) => {
    // Normalise: social_media can be negative (good signal)
    const displayVal = Math.max(0, val);
    const pct        = Math.min(100, displayVal);
    const barColor   = pct === 0 ? '#2a3040'
                     : pct < 30  ? '#00e5a0'
                     : pct < 60  ? '#ffb347'
                     : '#ff4d6d';

    grid.innerHTML += `
      <div class="feature-item">
        <div class="feature-name">${featureNames[key] || key}</div>
        <div class="feature-bar-wrap">
          <div class="feature-bar" style="width:${pct}%; background:${barColor};"></div>
        </div>
        <div class="feature-val" style="color:${barColor}">${displayVal.toFixed(0)}</div>
      </div>
    `;
  });

  // ── Warnings ──
  const warnCard = document.getElementById('warningsCard');
  const warnList = document.getElementById('warningsList');
  warnList.innerHTML = '';
  if (data.warnings.length === 0) {
    warnCard.style.display = 'none';
  } else {
    warnCard.style.display = 'block';
    data.warnings.forEach(w => {
      const li = document.createElement('li');
      li.textContent = w;
      li.style.borderLeft = '3px solid #ffb347';
      warnList.appendChild(li);
    });
  }

  // ── Recommendations ──
  const recsList = document.getElementById('recsList');
  recsList.innerHTML = '';
  data.recommendations.forEach(r => {
    const li = document.createElement('li');
    li.textContent = r;
    recsList.appendChild(li);
  });

  // Scroll to result
  resultDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Allow pressing Enter in the input field
document.addEventListener('DOMContentLoaded', () => {
  const input = document.getElementById('urlInput');
  if (input) {
    input.addEventListener('keydown', e => {
      if (e.key === 'Enter') analyzeURL();
    });
  }
});
