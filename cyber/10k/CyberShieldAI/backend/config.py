"""Application configuration."""

import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOTENV_PATH = os.path.join(BASE_DIR, '.env')
load_dotenv(DOTENV_PATH)


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-dev-secret')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 604800)))

    REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, '..'))
    INSTANCE_DIR = os.path.join(REPO_ROOT, 'instance')
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    _default_sqlite = os.path.join(INSTANCE_DIR, 'cybershield.db').replace('\\', '/')

    database_url = os.getenv('DATABASE_URL', f'sqlite:///{_default_sqlite}')
    if database_url.startswith('sqlite:///') and not database_url.startswith('sqlite:////'):
        db_file = database_url.replace('sqlite:///', '', 1)
        if not os.path.isabs(db_file):
            db_file = os.path.join(INSTANCE_DIR, os.path.basename(db_file))
            database_url = f'sqlite:///{db_file.replace(chr(92), "/")}'

    SQLALCHEMY_DATABASE_URI = database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True, 'pool_recycle': 300}

    MAX_FAILED_LOGIN_ATTEMPTS = int(os.getenv('MAX_FAILED_LOGIN_ATTEMPTS', 5))
    ACCOUNT_LOCK_DURATION_MINUTES = int(os.getenv('ACCOUNT_LOCK_DURATION_MINUTES', 30))

    ML_MODEL_PATH = os.path.abspath(
        os.getenv('ML_MODEL_PATH', os.path.join(REPO_ROOT, 'ml_model', 'phishing_model.pkl'))
    )

    EMAIL_MODEL_PATH = os.getenv('EMAIL_MODEL_PATH')
    if EMAIL_MODEL_PATH:
        if not os.path.isabs(EMAIL_MODEL_PATH):
            EMAIL_MODEL_PATH = os.path.abspath(os.path.join(BASE_DIR, EMAIL_MODEL_PATH))
    else:
        EMAIL_MODEL_PATH = os.path.join(REPO_ROOT, 'ml_model', 'email_detection', 'bert_model')

    EMAIL_MODEL_PATH = os.path.abspath(EMAIL_MODEL_PATH)

    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
