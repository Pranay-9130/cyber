"""Phishing detection ML model loader and predictor."""

import os
import logging
import joblib
import numpy as np

logger = logging.getLogger(__name__)

THREAT_LEVELS = {'Safe': 'Low', 'Suspicious': 'Medium', 'Phishing': 'High'}
SUSPICIOUS_LOW = 0.35
SUSPICIOUS_HIGH = 0.65


class PhishingDetector:
    """Load and use the trained phishing detection model."""

    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.feature_names = None
        self.feature_medians = None
        self.schema_type = 'kaggle'
        self.label_map = {0: 'Safe', 1: 'Phishing'}
        self._load_model()

    def _load_model(self):
        if not os.path.exists(self.model_path):
            logger.warning(f"Model not found at {self.model_path}. Using rule-based fallback.")
            return
        try:
            data = joblib.load(self.model_path)
            self.model = data['model']
            self.feature_names = data.get('feature_names')
            self.feature_medians = data.get('feature_medians', {})
            self.schema_type = data.get('schema_type', 'kaggle')
            self.label_map = data.get('label_map', {0: 'Safe', 1: 'Phishing'})
            logger.info(
                f"Model loaded ({data.get('model_name', 'unknown')}, "
                f"schema={self.schema_type}, AUC={data.get('metrics', {}).get('roc_auc', 'n/a')})"
            )
        except Exception as e:
            logger.error(f"Failed to load model: {e}")

    def predict(self, features: np.ndarray, url: str = None) -> dict:
        """Predict phishing classification from features or URL."""
        if self.model is not None and url and self.feature_names:
            from backend.utils.url_features import extract_url_features
            features = extract_url_features(
                url, self.feature_names, self.feature_medians, self.schema_type
            )

        if self.model is not None:
            proba = self.model.predict_proba(features)[0]
            classes = list(self.model.classes_)

            if len(classes) == 2:
                phishing_prob = float(proba[classes.index(1)] if 1 in classes else proba[-1])
                if phishing_prob >= SUSPICIOUS_HIGH:
                    prediction = 'Phishing'
                    risk_score = phishing_prob
                elif phishing_prob <= SUSPICIOUS_LOW:
                    prediction = 'Safe'
                    risk_score = 1 - phishing_prob
                else:
                    prediction = 'Suspicious'
                    risk_score = phishing_prob
            else:
                prediction_idx = int(self.model.predict(features)[0])
                prediction = {0: 'Safe', 1: 'Suspicious', 2: 'Phishing'}.get(prediction_idx, 'Suspicious')
                risk_score = float(max(proba))
        else:
            prediction, risk_score = self._rule_based_predict(features)

        return {
            'prediction': prediction,
            'risk_score': round(risk_score, 4),
            'threat_level': THREAT_LEVELS.get(prediction, 'Medium'),
        }

    def _rule_based_predict(self, features: np.ndarray) -> tuple:
        """Fallback rule-based prediction when ML model unavailable."""
        f = features[0]
        score = 0.0
        if len(f) >= 9:
            if f[2] == 0:
                score += 0.2
            if f[4] == 1:
                score += 0.3
            if f[5] >= 2:
                score += 0.3
            if f[8] < 0.5:
                score += 0.2
        if score >= 0.7:
            return 'Phishing', score
        elif score >= 0.4:
            return 'Suspicious', score
        return 'Safe', score
