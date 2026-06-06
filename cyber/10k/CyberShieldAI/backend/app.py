"""CyberShield AI - Flask Application Entry Point."""

import logging
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from backend.config import Config
from backend.models import db, User
import bcrypt


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    logging.basicConfig(
        level=getattr(logging, app.config.get('LOG_LEVEL', 'INFO')),
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    )

    cors_origins = [
        'http://localhost:5173',
        'http://127.0.0.1:5173',
        'http://localhost:3000',
        'http://127.0.0.1:3000',
        'http://localhost:4173',
        'http://127.0.0.1:4173',
    ]
    CORS(app, origins=cors_origins, supports_credentials=True)
    db.init_app(app)
    JWTManager(app)

    limiter = Limiter(
        get_remote_address,
        app=app,
        default_limits=['200 per hour'],
        storage_uri='memory://',
    )

    from backend.routes.auth import auth_bp
    from backend.routes.phishing import phishing_bp
    from backend.routes.dashboard import dashboard_bp
    from backend.routes.alerts import alerts_bp
    from backend.routes.admin import admin_bp
    from backend.routes.email_message_scan import email_message_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(phishing_bp, url_prefix='/api/phishing')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(alerts_bp, url_prefix='/api/alerts')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(email_message_bp)  # URL prefix already defined in blueprint

    limiter.limit('5 per minute')(app.view_functions['auth.login'])
    limiter.limit('10 per hour')(app.view_functions['auth.register'])

    @app.route('/api/health')
    def health():
        return jsonify({'status': 'healthy', 'service': 'CyberShield AI'}), 200

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Resource not found.'}), 404

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'error': 'Internal server error.'}), 500

    @app.errorhandler(429)
    def rate_limit_exceeded(e):
        return jsonify({'error': 'Rate limit exceeded. Please try again later.'}), 429

    with app.app_context():
        db.create_all()
        _seed_admin(app)

    return app


def _seed_admin(app):
    """Create default admin user if none exists."""
    admin_email = os.getenv('ADMIN_EMAIL', 'admin@cybershield.ai')
    admin_password = os.getenv('ADMIN_PASSWORD', 'Admin@123456')

    if not User.query.filter_by(email=admin_email).first():
        password_hash = bcrypt.hashpw(
            admin_password.encode('utf-8'), bcrypt.gensalt(rounds=12)
        ).decode('utf-8')
        admin = User(
            name='Admin User',
            email=admin_email,
            password_hash=password_hash,
            role='admin',
        )
        db.session.add(admin)
        db.session.commit()
        logging.getLogger(__name__).info(f'Default admin created: {admin_email}')


app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
