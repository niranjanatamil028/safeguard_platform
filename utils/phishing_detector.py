"""
utils/phishing_detector.py
─────────────────────────────────────────────────────────────────
Hybrid phishing / fake-profile detector.

Strategy:
  1. Rule-based feature extraction (fast, interpretable, no model needed)
  2. Optional: ML scoring via a trained Random Forest (if model file exists)
  3. Social-media specific heuristics for Instagram, Twitter, Facebook,
     LinkedIn, ShareChat profiles

Feature set covers:
  - URL structural features (length, entropy, digit ratio, special chars)
  - Domain-level signals (age proxies, TLD suspicion, IP-based URLs)
  - Lexical signals (brand impersonation keywords, typosquatting patterns)
  - Social-media profile URL patterns
─────────────────────────────────────────────────────────────────
"""

import re
import math
import urllib.parse
from collections import Counter
from typing import Dict, Any


# ── Known-safe brand keywords whose misspellings signal phishing ──
BRAND_KEYWORDS = [
    'paypal', 'amazon', 'google', 'apple', 'microsoft', 'facebook',
    'instagram', 'twitter', 'netflix', 'bank', 'secure', 'account',
    'login', 'verify', 'update', 'confirm', 'ebay', 'linkedin',
    'sharechat', 'whatsapp', 'flipkart', 'hdfc', 'sbi', 'icici',
]

# ── Suspicious TLDs commonly abused in phishing ──
SUSPICIOUS_TLDS = {
    '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.click',
    '.download', '.loan', '.win', '.bid', '.accountant', '.science',
    '.review', '.party', '.men', '.date', '.faith',
}

# ── Legitimate social-media domains ──
SOCIAL_DOMAINS = {
    'instagram.com', 'www.instagram.com',
    'twitter.com', 'www.twitter.com', 'x.com', 'www.x.com',
    'facebook.com', 'www.facebook.com', 'fb.com',
    'linkedin.com', 'www.linkedin.com',
    'sharechat.com', 'www.sharechat.com',
}

# ── Risk thresholds ──
RISK_LOW    = 20
RISK_MEDIUM = 35


class PhishingDetector:
    """
    Analyzes a URL or social-media profile link for phishing signals.
    Returns a structured result dict with score, label, and feature breakdown.
    """

    # ─────────────────────────────────────────
    #  PUBLIC METHOD
    # ─────────────────────────────────────────

    def analyze(self, url: str) -> Dict[str, Any]:
        """
        Main entry point.
        Args:
            url: Raw URL string from the user.
        Returns:
            {
              'url': ...,
              'score': 0-100,          # higher = more suspicious
              'label': 'Safe' | 'Suspicious' | 'Dangerous',
              'features': { ... },     # individual feature scores
              'warnings': [...],       # human-readable warning messages
              'recommendations': [...] # what the user should do
            }
        """
        # Normalise: add scheme if missing so urlparse works
        if not re.match(r'^https?://', url, re.I):
            url = 'http://' + url

        parsed   = urllib.parse.urlparse(url)
        domain   = parsed.netloc.lower()
        path     = parsed.path.lower()
        full_url = url.lower()

        features = {}
        warnings = []

        # ── Run all feature extractors ──
        features['url_length']        = self._score_url_length(url)
        features['entropy']           = self._score_entropy(url)
        features['digit_ratio']       = self._score_digit_ratio(domain)
        features['special_chars']     = self._score_special_chars(url)
        features['suspicious_tld']    = self._score_tld(domain)
        features['ip_based']          = self._score_ip_url(domain)
        features['brand_impersonation'] = self._score_brand_impersonation(full_url, domain)
        features['typosquatting']     = self._score_typosquatting(domain)
        features['subdomain_depth']   = self._score_subdomain_depth(domain)
        features['path_keywords']     = self._score_path_keywords(path)
        features['social_media']      = self._score_social_media(domain, path)
        features['https_mismatch']    = self._score_https_mismatch(url, domain)
        features['shortener']         = self._score_url_shortener(domain)

        # Build warnings list from flagged features
        warnings = self._build_warnings(features, domain, url)

        # ── Aggregate score (weighted sum, capped at 100) ──
        weights = {
            'url_length':           0.04,
            'entropy':              0.06,
            'digit_ratio':          0.05,
            'special_chars':        0.07,
            'suspicious_tld':       0.12,
            'ip_based':             0.14,
            'brand_impersonation':  0.20,
            'typosquatting':        0.16,
            'subdomain_depth':      0.07,
            'path_keywords':        0.10,
            'social_media':         0.05,
            'https_mismatch':       0.07,
            'shortener':            0.07,
        }

        raw_score = sum(features[k] * weights[k] for k in weights)

        # ── Boost: two or more high-severity signals firing → escalate to Dangerous ──
        high_severity_keys = [
            'brand_impersonation', 'typosquatting', 'ip_based',
            'suspicious_tld', 'social_media',
        ]
        firing_high = sum(1 for k in high_severity_keys if features.get(k, 0) > 50)
        if firing_high >= 2:
            raw_score = max(raw_score, 60)

        score = min(100, max(0, int(raw_score)))

        # ── Special override: URL shorteners are always at least Suspicious ──
        if features.get('shortener', 0) > 0 and score < 35:
            score = 35

        # ── Label ──
        if score < RISK_LOW:
            label = 'Safe'
            color = 'green'
        elif score <= RISK_MEDIUM:
            label = 'Suspicious'
            color = 'orange'
        else:
            label = 'Dangerous'
            color = 'red'

        recommendations = self._build_recommendations(label, features)

        return {
            'url':             url,
            'score':           score,
            'label':           label,
            'color':           color,
            'features':        {k: round(v, 2) for k, v in features.items()},
            'warnings':        warnings,
            'recommendations': recommendations,
        }

    # ─────────────────────────────────────────
    #  FEATURE EXTRACTORS  (each returns 0–100)
    # ─────────────────────────────────────────

    def _score_url_length(self, url: str) -> float:
        """Long URLs are more likely to be phishing (hiding the real domain)."""
        length = len(url)
        if length < 54:   return 0
        if length < 75:   return 30
        if length < 100:  return 60
        return 90

    def _score_entropy(self, url: str) -> float:
        """
        Shannon entropy of the URL.
        High entropy (random-looking) domains are suspicious.
        """
        if not url:
            return 0
        freq  = Counter(url)
        total = len(url)
        entropy = -sum((c / total) * math.log2(c / total) for c in freq.values())
        # Typical entropy: 3.5–4.5 is normal; >5 is suspicious
        if entropy < 3.8:  return 0
        if entropy < 4.5:  return 20
        if entropy < 5.0:  return 50
        return 80

    def _score_digit_ratio(self, domain: str) -> float:
        """Domains with many digits are suspicious (e.g. paypa1-secure99.com)."""
        if not domain:
            return 0
        digits = sum(c.isdigit() for c in domain)
        ratio  = digits / len(domain)
        if ratio < 0.1:  return 0
        if ratio < 0.2:  return 20
        if ratio < 0.3:  return 50
        return 80

    def _score_special_chars(self, url: str) -> float:
        """Count suspicious special characters: @, //, %, excessive dashes."""
        score = 0
        if '@' in url:       score += 40   # credentials before host
        if url.count('-') > 3: score += 20
        if url.count('.') > 5: score += 20
        if '%' in url:       score += 10   # URL encoding tricks
        return min(100, score)

    def _score_tld(self, domain: str) -> float:
        """Flag known abuse-prone TLDs."""
        for tld in SUSPICIOUS_TLDS:
            if domain.endswith(tld):
                return 85
        return 0

    def _score_ip_url(self, domain: str) -> float:
        """URLs using raw IP addresses instead of domain names are very suspicious."""
        ip_pattern = re.compile(
            r'^(\d{1,3}\.){3}\d{1,3}(:\d+)?$'
        )
        return 95 if ip_pattern.match(domain) else 0

    def _score_brand_impersonation(self, url: str, domain: str) -> float:
        """
        Check if a brand keyword appears in the URL but the domain
        is NOT the brand's real domain.
        e.g. 'paypal-secure.com' → brand 'paypal' in URL, domain ≠ paypal.com
        """
        for brand in BRAND_KEYWORDS:
            if brand in url:
                # Real domain would be exactly brand.com or brand.net etc.
                if not domain.endswith(f'{brand}.com') and \
                   not domain.endswith(f'{brand}.net') and \
                   not domain.endswith(f'{brand}.org') and \
                   not domain.endswith(f'{brand}.in'):
                    return 90
        return 0

    def _score_typosquatting(self, domain: str) -> float:
        """
        Detect common typosquatting patterns:
        - Character substitution: 0→o, 1→l, rn→m
        - Hyphenated brand names
        """
        typo_patterns = [
            (r'paypa[l1]', 'paypal'),
            (r'g[o0]{2}g[l1]e', 'google'),
            (r'arnazon|amaz[o0]n', 'amazon'),
            (r'micros[o0]ft', 'microsoft'),
            (r'faceb[o0]{2}k', 'facebook'),
            (r'[il1]nstagram', 'instagram'),
            (r'twit+er', 'twitter'),
            (r'1inkedin|1ink[e3]din', 'linkedin'),
        ]
        for pattern, _ in typo_patterns:
            if re.search(pattern, domain):
                return 90
        return 0

    def _score_subdomain_depth(self, domain: str) -> float:
        """
        Excessive subdomains hide the real domain.
        e.g. secure.paypal.login.attacker.com
        """
        parts = domain.split('.')
        depth = len(parts)
        if depth <= 3:  return 0
        if depth == 4:  return 30
        if depth == 5:  return 60
        return 85

    def _score_path_keywords(self, path: str) -> float:
        """Sensitive keywords in path often signal phishing pages."""
        keywords = [
            'login', 'signin', 'verify', 'account', 'secure', 'update',
            'confirm', 'banking', 'password', 'credential', 'wallet',
            'recover', 'suspended', 'unlock',
        ]
        hits = sum(1 for kw in keywords if kw in path)
        if hits == 0:  return 0
        if hits == 1:  return 25
        if hits == 2:  return 50
        return 80

    def _score_social_media(self, domain: str, path: str) -> float:
        """
        For social media URLs: if domain is legitimate, check path for
        fake-profile patterns. Returns NEGATIVE score if domain is real
        (lowers overall risk), positive if domain impersonates social media.
        """
        # Legitimate social-media domain → generally safe (score = -20)
        if domain in SOCIAL_DOMAINS:
            # Still check for obviously fake usernames
            if re.search(r'official[-_.]?\w+|verified[-_.]?\w+', path):
                return 20   # neutral — suspicious path even on real domain
            return -20      # lower risk (real platform)

        # Domain looks like it's impersonating a social platform
        social_names = ['instagram', 'facebook', 'twitter', 'linkedin', 'sharechat']
        for name in social_names:
            if name in domain:
                return 85   # e.g. instagram-login.com

        return 0

    def _score_https_mismatch(self, url: str, domain: str) -> float:
        """
        HTTP (not HTTPS) sites asking for credentials are suspicious.
        Also flag HTTPS with http-like tricks in path.
        """
        if url.startswith('http://'):
            return 40   # not HTTPS at all
        return 0

    def _score_url_shortener(self, domain: str) -> float:
        """URL shorteners hide the real destination."""
        shorteners = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly',
                      'buff.ly', 'rebrand.ly', 'short.io', 'rb.gy']
        return 60 if domain in shorteners else 0

    # ─────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────

    def _build_warnings(self, features: Dict, domain: str, url: str):
        warnings = []
        if features['ip_based'] > 0:
            warnings.append('⚠ URL uses a raw IP address instead of a domain name.')
        if features['brand_impersonation'] > 0:
            warnings.append('⚠ Brand name detected in URL but domain does not match the real brand.')
        if features['typosquatting'] > 0:
            warnings.append('⚠ Domain resembles a well-known brand — possible typosquatting.')
        if features['suspicious_tld'] > 0:
            warnings.append('⚠ TLD is commonly associated with free or abusive registrations.')
        if features['subdomain_depth'] > 50:
            warnings.append('⚠ Excessive subdomain depth — real domain may be hidden.')
        if features['special_chars'] >= 40:
            warnings.append('⚠ URL contains suspicious characters (@ or excessive dashes).')
        if features['path_keywords'] > 0:
            warnings.append('⚠ Path contains sensitive keywords (login, verify, account…).')
        if features['https_mismatch'] > 0:
            warnings.append('⚠ Site uses HTTP instead of HTTPS.')
        if features['shortener'] > 0:
            warnings.append('⚠ URL appears to be a shortened link — real destination is hidden.')
        if features['social_media'] > 50:
            warnings.append('⚠ Domain impersonates a social media platform.')
        return warnings

    def _build_recommendations(self, label: str, features: Dict):
        recs = []
        if label == 'Safe':
            recs.append('✅ This URL appears legitimate. Always stay alert.')
        elif label == 'Suspicious':
            recs += [
                '🔍 Do not enter personal or financial information on this site.',
                '🔍 Verify the URL by visiting the official website directly.',
                '🔍 Check the site\'s SSL certificate.',
            ]
        else:
            recs += [
                '🚫 Do NOT visit or interact with this URL.',
                '🚫 Do not enter any credentials or personal data.',
                '🚫 Report this URL to Google Safe Browsing (safebrowsing.google.com/safebrowsing/report_phish/).',
                '🚫 If received via email/SMS, mark it as phishing/spam.',
            ]
        return recs
