"""Security alerts routes."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import db, Alert, User

alerts_bp = Blueprint('alerts', __name__)


@alerts_bp.route('', methods=['GET'])
@jwt_required()
def get_alerts():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    status = request.args.get('status')
    severity = request.args.get('severity')

    query = Alert.query
    if user.role != 'admin':
        query = query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    if severity:
        query = query.filter_by(severity=severity)

    alerts = query.order_by(Alert.created_at.desc()).all()
    return jsonify({'alerts': [a.to_dict() for a in alerts]}), 200


@alerts_bp.route('/<int:alert_id>', methods=['PUT'])
@jwt_required()
def update_alert(alert_id):
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    alert = db.session.get(Alert, alert_id)

    if not alert:
        return jsonify({'error': 'Alert not found.'}), 404
    if user.role != 'admin' and alert.user_id != user_id:
        return jsonify({'error': 'Access denied.'}), 403

    data = request.get_json() or {}
    if 'status' in data and data['status'] in ('active', 'acknowledged', 'resolved'):
        alert.status = data['status']

    db.session.commit()
    return jsonify({'alert': alert.to_dict()}), 200
