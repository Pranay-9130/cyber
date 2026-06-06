"""Phishing detection routes."""

import logging
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import db, PhishingScan, Alert
from backend.utils.validators import validate_url
from backend.utils.url_features import extract_url_features, get_recommendation
from backend.utils.ml_predictor import PhishingDetector

phishing_bp = Blueprint('phishing', __name__)
logger = logging.getLogger(__name__)

_detector = None


def get_detector():
    global _detector
    if _detector is None:
        model_path = current_app.config['ML_MODEL_PATH']
        _detector = PhishingDetector(model_path)
    return _detector


@phishing_bp.route('/check', methods=['POST'])
@jwt_required()
def check_url():
    data = request.get_json() or {}
    url_input = (data.get('url') or '').strip()

    valid, result = validate_url(url_input)
    if not valid:
        return jsonify({'error': result}), 400

    url = result
    user_id = int(get_jwt_identity())

    detector = get_detector()
    features = extract_url_features(
        url,
        detector.feature_names,
        detector.feature_medians,
        getattr(detector, 'schema_type', 'kaggle'),
    )
    prediction_result = detector.predict(features, url=url)

    scan = PhishingScan(
        user_id=user_id,
        url=url,
        prediction=prediction_result['prediction'],
        risk_score=prediction_result['risk_score'],
    )
    db.session.add(scan)

    if prediction_result['prediction'] == 'Phishing':
        alert = Alert(
            user_id=user_id,
            title='Phishing URL Detected',
            message=f'Phishing URL detected during scan: {url}',
            severity='Critical',
        )
        db.session.add(alert)
    elif prediction_result['prediction'] == 'Suspicious':
        alert = Alert(
            user_id=user_id,
            title='Suspicious Activity',
            message=f'Suspicious URL detected during scan: {url}',
            severity='Medium',
        )
        db.session.add(alert)

    db.session.commit()
    logger.info(f"URL scanned by user {user_id}: {prediction_result['prediction']}")

    return jsonify({
        'url': url,
        'prediction': prediction_result['prediction'],
        'risk_score': prediction_result['risk_score'],
        'threat_level': prediction_result['threat_level'],
        'recommendation': get_recommendation(
            prediction_result['prediction'], prediction_result['risk_score']
        ),
        'scan_id': scan.id,
    }), 200


@phishing_bp.route('/history', methods=['GET'])
@jwt_required()
def scan_history():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    pagination = PhishingScan.query.filter_by(user_id=user_id)\
        .order_by(PhishingScan.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'scans': [s.to_dict() for s in pagination.items],
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages,
    }), 200
