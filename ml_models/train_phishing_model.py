"""
ml_models/train_phishing_model.py
─────────────────────────────────────────────────────────────────
Optional: Train a Random Forest classifier on phishing URL data.

This script:
  1. Generates synthetic training data using the feature extractor
  2. Trains a Random Forest model
  3. Saves the model as phishing_model.pkl

In production, replace synthetic data with real labelled datasets:
  - PhishTank CSV export: https://phishtank.org/developer_info.php
  - OpenPhish feed:       https://openphish.com/
  - Alexa top 1M (safe):  https://www.alexa.com/topsites

Usage:
  python ml_models/train_phishing_model.py
─────────────────────────────────────────────────────────────────
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from utils.phishing_detector import PhishingDetector


# ── Sample labelled URL dataset ──
# Format: (url, label)  — 0 = safe, 1 = phishing
LABELLED_URLS = [
    # Safe
    ('https://www.google.com', 0),
    ('https://www.amazon.in', 0),
    ('https://www.linkedin.com/in/user', 0),
    ('https://github.com/python', 0),
    ('https://www.youtube.com/watch?v=abc', 0),
    ('https://docs.python.org/3/', 0),
    ('https://stackoverflow.com/questions/12345', 0),
    ('https://www.instagram.com/nasa', 0),
    ('https://www.flipkart.com/product/p/item', 0),
    ('https://www.hdfc.com/home-loans', 0),

    # Phishing / fake
    ('http://paypa1-secure.tk/login', 1),
    ('http://amazon-order-confirm.xyz/verify', 1),
    ('https://facebook-security-alert.ml/account', 1),
    ('http://192.168.1.1/paypal/signin', 1),
    ('http://instagram-login-verify.com/account', 1),
    ('https://hdfc-bank-alert.loan/update', 1),
    ('http://twitter-suspended.ml/unlock', 1),
    ('https://apple-id-verify.click/signin', 1),
    ('http://secure.login.paypal.user.attacker.com/verify', 1),
    ('http://linkedin.support-login.com/signin', 1),
]


def extract_feature_vector(url: str, detector: PhishingDetector) -> list:
    """Convert a URL into a numeric feature vector for ML training."""
    result = detector.analyze(url)
    features = result['features']
    # Return features in consistent order
    keys = sorted(features.keys())
    return [features[k] for k in keys]


def train_model():
    detector = PhishingDetector()

    print('Extracting features...')
    X, y = [], []
    for url, label in LABELLED_URLS:
        try:
            vec = extract_feature_vector(url, detector)
            X.append(vec)
            y.append(label)
        except Exception as e:
            print(f'  Skipping {url}: {e}')

    X = np.array(X)
    y = np.array(y)

    # Split into train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f'Training on {len(X_train)} samples, testing on {len(X_test)}...')

    # Train Random Forest
    clf = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        class_weight='balanced',  # handle imbalanced phishing datasets
    )
    clf.fit(X_train, y_train)

    # Evaluate
    y_pred = clf.predict(X_test)
    print('\nClassification Report:')
    print(classification_report(y_test, y_pred, target_names=['Safe', 'Phishing']))

    # Save model
    model_path = os.path.join(os.path.dirname(__file__), 'phishing_model.pkl')
    joblib.dump({'model': clf, 'feature_keys': sorted(
        PhishingDetector().analyze('https://example.com')['features'].keys()
    )}, model_path)
    print(f'\n✅ Model saved to {model_path}')
    return model_path


if __name__ == '__main__':
    train_model()
