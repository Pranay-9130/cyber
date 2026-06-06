"""Email and Message Phishing Detection Routes"""

import logging
import os
import sys
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import db, EmailScan, MessageScan

logger = logging.getLogger(__name__)

# Add ml_model to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'ml_model'))

email_message_bp = Blueprint('email_message', __name__, url_prefix='/api/scan')

# Global inference engine instance
_inference_engine = None


def get_inference_engine():
    """Get or create inference engine (lazy loading)"""
    global _inference_engine
    if _inference_engine is None:
        try:
            from email_detection import create_inference_engine
            
            # Get model path from config
            model_path = current_app.config.get('EMAIL_MODEL_PATH')
            logger.info(f"Creating inference engine with model_path={model_path}")
            _inference_engine = create_inference_engine(model_path)
            logger.info("Email inference engine loaded")
        except Exception as e:
            logger.error(f"Failed to load inference engine: {str(e)}")
            raise
    return _inference_engine


@email_message_bp.route('/email', methods=['POST'])
@jwt_required()
def scan_email():
    """
    Scan email for phishing content

    Request body:
    {
        "content": "email text content"
    }

    Response:
    {
        "status": "success",
        "detection_type": "email",
        "result": {
            "label": "phishing" | "legitimate",
            "confidence": 0.0-1.0,
            "risk_score": 0-100,
            "risk_level": "LOW|MEDIUM|HIGH",
            "explanation": "explanation string",
            "indicators": {keyword: score, ...}
        }
    }
    """
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    email_content = (data.get('content') or '').strip()

    # Validation
    if not email_content:
        return jsonify({'error': 'Email content is required'}), 400

    if len(email_content) > 50000:
        return jsonify({'error': 'Email content exceeds maximum length (50000 chars)'}), 400

    try:
        logger.info(f"User {user_id} scanning email (length: {len(email_content)})")

        inference = get_inference_engine()
        result = inference.predict_email(email_content)

        if result.get('status') == 'success':
            scan = EmailScan(
                user_id=int(user_id),
                content=email_content,
                prediction=result['result']['label'],
                confidence=result['result']['confidence'],
                risk_score=result['result']['risk_score'],
            )
            db.session.add(scan)
            db.session.commit()

        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Email scan error: {str(e)}")
        return jsonify({
            'error': 'Email scanning failed',
            'details': str(e)
        }), 500


@email_message_bp.route('/message', methods=['POST'])
@jwt_required()
def scan_message():
    """
    Scan SMS/message for phishing content

    Request body:
    {
        "content": "message text content"
    }

    Response:
    {
        "status": "success",
        "detection_type": "message",
        "result": {
            "label": "phishing" | "legitimate",
            "confidence": 0.0-1.0,
            "risk_score": 0-100,
            "risk_level": "LOW|MEDIUM|HIGH",
            "explanation": "explanation string",
            "indicators": {keyword: score, ...}
        }
    }
    """
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    message_content = (data.get('content') or '').strip()

    # Validation
    if not message_content:
        return jsonify({'error': 'Message content is required'}), 400

    if len(message_content) > 50000:
        return jsonify({'error': 'Message content exceeds maximum length (50000 chars)'}), 400

    try:
        logger.info(f"User {user_id} scanning message (length: {len(message_content)})")

        inference = get_inference_engine()
        result = inference.predict_message(message_content)

        if result.get('status') == 'success':
            scan = MessageScan(
                user_id=int(user_id),
                content=message_content,
                prediction=result['result']['label'],
                confidence=result['result']['confidence'],
                risk_score=result['result']['risk_score'],
            )
            db.session.add(scan)
            db.session.commit()

        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Message scan error: {str(e)}")
        return jsonify({
            'error': 'Message scanning failed',
            'details': str(e)
        }), 500


@email_message_bp.route('/url', methods=['POST'])
@jwt_required()
def scan_url():
    """
    Scan URL for phishing (uses existing URL detector)

    Request body:
    {
        "url": "url to scan"
    }
    """
    from backend.utils.validators import validate_url
    from backend.utils.url_features import extract_url_features, get_recommendation
    from backend.utils.ml_predictor import PhishingDetector

    user_id = get_jwt_identity()
    data = request.get_json() or {}
    url = (data.get('url') or '').strip()

    # Validation
    if not url:
        return jsonify({'error': 'URL is required'}), 400

    if not validate_url(url):
        return jsonify({'error': 'Invalid URL format'}), 400

    try:
        logger.info(f"User {user_id} scanning URL: {url}")

        features = extract_url_features(url)
        model_path = current_app.config.get('ML_MODEL_PATH')
        detector = PhishingDetector(model_path)

        prediction = detector.predict(features)
        confidence = float(detector.get_confidence(features))
        recommendation = get_recommendation(prediction)

        result = {
            'status': 'success',
            'detection_type': 'url',
            'url': url,
            'result': {
                'label': 'phishing' if prediction == 1 else 'legitimate',
                'confidence': confidence,
                'risk_score': int(confidence * 100),
                'recommendation': recommendation
            },
            'model_info': {
                'name': 'Traditional ML',
                'type': 'Feature-based Classification'
            }
        }

        logger.info(f"URL scan result: {result['result']['label']}")
        return jsonify(result), 200

    except Exception as e:
        logger.error(f"URL scan error: {str(e)}")
        return jsonify({
            'error': 'URL scanning failed',
            'details': str(e)
        }), 500


@email_message_bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_scan():
    """
    Batch scan multiple items
    
    Request body:
    {
        "type": "email" | "message",
        "items": ["content1", "content2", ...]
    }
    """
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    scan_type = data.get('type', 'email').lower()
    items = data.get('items', [])
    
    # Validation
    if scan_type not in ['email', 'message']:
        return jsonify({'error': 'Invalid scan type'}), 400
    
    if not items or not isinstance(items, list):
        return jsonify({'error': 'Items array is required'}), 400
    
    if len(items) > 100:
        return jsonify({'error': 'Maximum 100 items per batch'}), 400
    
    try:
        logger.info(f"User {user_id} batch scanning {len(items)} {scan_type}s")
        
        inference = get_inference_engine()
        results = []
        
        for item in items:
            if scan_type == 'email':
                result = inference.predict_email(item)
            else:
                result = inference.predict_message(item)
            results.append(result)
        
        return jsonify({
            'status': 'success',
            'scan_type': scan_type,
            'total_items': len(items),
            'results': results
        }), 200
    
    except Exception as e:
        logger.error(f"Batch scan error: {str(e)}")
        return jsonify({
            'error': 'Batch scanning failed',
            'details': str(e)
        }), 500


@email_message_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        inference = get_inference_engine()
        stats = inference.get_model_stats()
        return jsonify({
            'status': 'healthy',
            'detectors': {
                'email': 'ready',
                'message': 'ready'
            },
            'model_stats': stats
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 503
