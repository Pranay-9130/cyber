"""Dashboard and threat monitoring routes."""

from datetime import datetime, timedelta, timezone
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from backend.models import db, PhishingScan, EmailScan, MessageScan, LoginLog, Alert, User

dashboard_bp = Blueprint('dashboard', __name__)


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


@dashboard_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    is_admin = user and user.role == 'admin'

    scan_query = PhishingScan.query
    if not is_admin:
        scan_query = scan_query.filter_by(user_id=user_id)

    email_query = EmailScan.query
    message_query = MessageScan.query
    if not is_admin:
        email_query = email_query.filter_by(user_id=user_id)
        message_query = message_query.filter_by(user_id=user_id)

    total_scans = scan_query.count() + email_query.count() + message_query.count()
    safe_count = scan_query.filter_by(prediction='Safe').count()
    safe_count += email_query.filter_by(prediction='legitimate').count()
    safe_count += message_query.filter_by(prediction='legitimate').count()
    suspicious_count = scan_query.filter_by(prediction='Suspicious').count()
    phishing_count = scan_query.filter_by(prediction='Phishing').count()
    phishing_count += email_query.filter_by(prediction='phishing').count()
    phishing_count += message_query.filter_by(prediction='phishing').count()

    alert_query = Alert.query
    if not is_admin:
        alert_query = alert_query.filter_by(user_id=user_id)
    active_alerts = alert_query.filter_by(status='active').count()

    login_query = LoginLog.query
    if not is_admin:
        login_query = login_query.filter_by(user_id=user_id)
    today_start = _utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_logins = login_query.filter(
        LoginLog.login_time >= today_start,
        LoginLog.status == 'success'
    ).count()

    return jsonify({
        'total_scans': total_scans,
        'safe_urls': safe_count,
        'suspicious_urls': suspicious_count,
        'phishing_urls': phishing_count,
        'active_alerts': active_alerts,
        'today_logins': today_logins,
        'total_users': User.query.count() if is_admin else None,
    }), 200


@dashboard_bp.route('/charts', methods=['GET'])
@jwt_required()
def get_charts():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    is_admin = user and user.role == 'admin'

    scan_query = PhishingScan.query
    email_query = EmailScan.query
    message_query = MessageScan.query
    login_query = LoginLog.query
    if not is_admin:
        scan_query = scan_query.filter_by(user_id=user_id)
        email_query = email_query.filter_by(user_id=user_id)
        message_query = message_query.filter_by(user_id=user_id)
        login_query = login_query.filter_by(user_id=user_id)

    daily_trend = []
    for i in range(6, -1, -1):
        day = _utcnow().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=i)
        next_day = day + timedelta(days=1)
        count = scan_query.filter(
            PhishingScan.created_at >= day,
            PhishingScan.created_at < next_day
        ).count()
        count += email_query.filter(
            EmailScan.created_at >= day,
            EmailScan.created_at < next_day
        ).count()
        count += message_query.filter(
            MessageScan.created_at >= day,
            MessageScan.created_at < next_day
        ).count()
        daily_trend.append({'date': day.strftime('%Y-%m-%d'), 'scans': count})

    threat_distribution = {
        'Safe': scan_query.filter_by(prediction='Safe').count()
                + email_query.filter_by(prediction='legitimate').count()
                + message_query.filter_by(prediction='legitimate').count(),
        'Suspicious': scan_query.filter_by(prediction='Suspicious').count(),
        'Phishing': scan_query.filter_by(prediction='Phishing').count()
                + email_query.filter_by(prediction='phishing').count()
                + message_query.filter_by(prediction='phishing').count(),
    }

    recent_scans = []
    recent_scans.extend(scan_query.order_by(PhishingScan.created_at.desc()).limit(10).all())
    recent_scans.extend(email_query.order_by(EmailScan.created_at.desc()).limit(10).all())
    recent_scans.extend(message_query.order_by(MessageScan.created_at.desc()).limit(10).all())
    recent_scans = sorted(recent_scans, key=lambda item: item.created_at, reverse=True)[:10]
    recent_logins = login_query.order_by(LoginLog.login_time.desc()).limit(10).all()

    alert_query = Alert.query
    if not is_admin:
        alert_query = alert_query.filter_by(user_id=user_id)
    recent_alerts = alert_query.order_by(Alert.created_at.desc()).limit(5).all()

    return jsonify({
        'daily_trend': daily_trend,
        'threat_distribution': threat_distribution,
        'recent_scans': [s.to_dict() for s in recent_scans],
        'recent_logins': [l.to_dict() for l in recent_logins],
        'recent_alerts': [a.to_dict() for a in recent_alerts],
    }), 200
