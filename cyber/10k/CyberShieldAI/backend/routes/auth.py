"""Authentication routes."""

import logging
from datetime import datetime, timedelta, timezone
import bcrypt
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity
)
from backend.models import db, User, LoginLog, Alert
from backend.utils.validators import validate_email, validate_password

auth_bp = Blueprint('auth', __name__)
logger = logging.getLogger(__name__)


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')


def _check_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


def _get_client_ip() -> str:
    return request.headers.get('X-Forwarded-For', request.remote_addr or '0.0.0.0').split(',')[0].strip()


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    confirm_password = data.get('confirm_password') or ''

    if not name or len(name) < 2:
        return jsonify({'error': 'Full name must be at least 2 characters.'}), 400

    valid, msg = validate_email(email)
    if not valid:
        return jsonify({'error': msg}), 400

    valid, msg = validate_password(password)
    if not valid:
        return jsonify({'error': msg}), 400

    if password != confirm_password:
        return jsonify({'error': 'Passwords do not match.'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered.'}), 409

    user = User(
        name=name,
        email=email,
        password_hash=_hash_password(password),
        role='user',
    )
    db.session.add(user)
    db.session.commit()
    logger.info(f"New user registered: {email}")

    return jsonify({'message': 'Registration successful.', 'user': user.to_dict()}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    remember_me = data.get('remember_me', False)
    ip_address = _get_client_ip()

    if not email or not password:
        return jsonify({'error': 'Email and password are required.'}), 400

    user = User.query.filter_by(email=email).first()

    if not user:
        log = LoginLog(user_id=None, ip_address=ip_address, status='failed')
        db.session.add(log)
        db.session.commit()
        return jsonify({'error': 'Invalid email or password.'}), 401

    if user.is_blocked:
        log = LoginLog(user_id=user.id, ip_address=ip_address, status='blocked')
        db.session.add(log)
        db.session.commit()
        return jsonify({'error': 'Account has been blocked. Contact administrator.'}), 403

    if user.locked_until and user.locked_until > datetime.now(timezone.utc).replace(tzinfo=None):
        remaining = (user.locked_until - datetime.now(timezone.utc).replace(tzinfo=None)).seconds // 60
        return jsonify({'error': f'Account locked. Try again in {remaining + 1} minutes.'}), 423

    if not _check_password(password, user.password_hash):
        user.failed_login_attempts += 1
        log = LoginLog(user_id=user.id, ip_address=ip_address, status='failed')
        db.session.add(log)

        max_attempts = current_app.config['MAX_FAILED_LOGIN_ATTEMPTS']
        if user.failed_login_attempts >= max_attempts:
            lock_minutes = current_app.config['ACCOUNT_LOCK_DURATION_MINUTES']
            user.locked_until = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=lock_minutes)
            alert = Alert(
                user_id=user.id,
                title='Multiple Failed Logins',
                message=f'Account locked after {max_attempts} failed login attempts from IP {ip_address}.',
                severity='High',
            )
            db.session.add(alert)
            db.session.commit()
            return jsonify({'error': f'Account locked for {lock_minutes} minutes due to failed attempts.'}), 423

        db.session.commit()
        remaining_attempts = max_attempts - user.failed_login_attempts
        return jsonify({
            'error': 'Invalid email or password.',
            'remaining_attempts': remaining_attempts,
        }), 401

    user.failed_login_attempts = 0
    user.locked_until = None
    log = LoginLog(user_id=user.id, ip_address=ip_address, status='success')
    db.session.add(log)
    db.session.commit()

    expires = current_app.config['JWT_ACCESS_TOKEN_EXPIRES'] if not remember_me else current_app.config['JWT_REFRESH_TOKEN_EXPIRES']
    access_token = create_access_token(identity=str(user.id), expires_delta=expires)
    refresh_token = create_refresh_token(identity=str(user.id))

    logger.info(f"User logged in: {email}")
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict(),
    }), 200


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found.'}), 404
    return jsonify({'user': user.to_dict()}), 200
