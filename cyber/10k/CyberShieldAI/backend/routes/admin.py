"""Admin panel routes."""

from datetime import datetime, timezone
from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from io import BytesIO
from backend.middleware.auth_middleware import admin_required
from backend.models import db, User, PhishingScan, Alert, LoginLog
from backend.utils.report_generator import generate_security_report

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({'users': [u.to_dict() for u in users]}), 200


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_user(user_id):
    current_id = int(get_jwt_identity())
    if user_id == current_id:
        return jsonify({'error': 'Cannot delete your own account.'}), 400

    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found.'}), 404

    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted successfully.'}), 200


@admin_bp.route('/users/<int:user_id>/block', methods=['PUT'])
@jwt_required()
@admin_required
def block_user(user_id):
    current_id = int(get_jwt_identity())
    if user_id == current_id:
        return jsonify({'error': 'Cannot block your own account.'}), 400

    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found.'}), 404

    data = request.get_json() or {}
    user.is_blocked = data.get('blocked', True)
    db.session.commit()
    action = 'blocked' if user.is_blocked else 'unblocked'
    return jsonify({'message': f'User {action} successfully.', 'user': user.to_dict()}), 200


@admin_bp.route('/scans', methods=['GET'])
@jwt_required()
@admin_required
def get_all_scans():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    pagination = PhishingScan.query.order_by(PhishingScan.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    scans = []
    for scan in pagination.items:
        scan_dict = scan.to_dict()
        scan_dict['user_name'] = scan.user.name if scan.user else 'Unknown'
        scan_dict['user_email'] = scan.user.email if scan.user else ''
        scans.append(scan_dict)

    return jsonify({
        'scans': scans,
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages,
    }), 200


@admin_bp.route('/alerts', methods=['GET'])
@jwt_required()
@admin_required
def get_all_alerts():
    alerts = Alert.query.order_by(Alert.created_at.desc()).all()
    result = []
    for alert in alerts:
        alert_dict = alert.to_dict()
        alert_dict['user_name'] = alert.user.name if alert.user else 'Unknown'
        result.append(alert_dict)
    return jsonify({'alerts': result}), 200


@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
@admin_required
def admin_stats():
    today_start = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0, tzinfo=None
    )
    return jsonify({
        'total_users': User.query.count(),
        'total_scans': PhishingScan.query.count(),
        'active_threats': Alert.query.filter_by(status='active').count(),
        'today_logins': LoginLog.query.filter(
            LoginLog.login_time >= today_start,
            LoginLog.status == 'success'
        ).count(),
        'phishing_scans': PhishingScan.query.filter_by(prediction='Phishing').count(),
        'blocked_users': User.query.filter_by(is_blocked=True).count(),
    }), 200


@admin_bp.route('/reports/generate', methods=['GET'])
@jwt_required()
def generate_report():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found.'}), 404

    scans = PhishingScan.query.filter_by(user_id=user_id)\
        .order_by(PhishingScan.created_at.desc()).all()
    alerts = Alert.query.filter_by(user_id=user_id)\
        .order_by(Alert.created_at.desc()).all()

    pdf_bytes = generate_security_report(user.name, scans, alerts)
    return send_file(
        BytesIO(pdf_bytes),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'cybershield_report_{user_id}.pdf',
    )
