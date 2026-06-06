"""URL feature extraction for phishing detection."""

import os
import sys
import numpy as np

ML_MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'ml_model'))
if ML_MODEL_DIR not in sys.path:
    sys.path.insert(0, ML_MODEL_DIR)

from feature_extractor import build_feature_vector, extract_features_from_url
from uci_feature_extractor import build_uci_feature_vector


def extract_url_features(
    url: str,
    feature_names: list = None,
    feature_medians: dict = None,
    schema_type: str = 'kaggle',
) -> np.ndarray:
    """Extract feature vector from URL based on trained model schema."""
    if feature_names and feature_medians is not None:
        if schema_type == 'uci':
            return np.array([build_uci_feature_vector(url, feature_names, feature_medians)])
        return np.array([build_feature_vector(url, feature_names, feature_medians)])

    extracted = extract_features_from_url(url)
    return np.array([[
        extracted.get('length_url', 0),
        extracted.get('qty_dot_url', 0),
        1 if url.startswith('https') else 0,
        extracted.get('qty_hashtag_url', 0) + extracted.get('qty_at_url', 0),
        extracted.get('domain_in_ip', 0),
        extracted.get('qty_hyphen_url', 0),
        extracted.get('qty_hyphen_domain', 0),
        max(0, extracted.get('qty_dot_domain', 0) - 1),
        0.85,
    ]])


def get_recommendation(prediction: str, risk_score: float) -> str:
    """Return security recommendation based on prediction."""
    recommendations = {
        'Safe': 'This URL appears safe. Standard browsing precautions apply.',
        'Suspicious': 'Exercise caution. Verify the domain through official channels before entering credentials.',
        'Phishing': 'Do NOT visit this URL or enter any personal information. Report to your security team immediately.',
    }
    base = recommendations.get(prediction, 'Unable to determine. Proceed with caution.')
    if risk_score > 0.8:
        base += ' High risk score detected.'
    return base
