"""Input validation utilities."""

import re
from urllib.parse import urlparse


EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
PASSWORD_REGEX = re.compile(
    r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&#])[A-Za-z\d@$!%*?&#]{8,}$'
)


def validate_email(email: str) -> tuple[bool, str]:
    if not email or not EMAIL_REGEX.match(email):
        return False, 'Invalid email format.'
    return True, ''


def validate_password(password: str) -> tuple[bool, str]:
    if not password:
        return False, 'Password is required.'
    if len(password) < 8:
        return False, 'Password must be at least 8 characters.'
    if not PASSWORD_REGEX.match(password):
        return False, (
            'Password must contain uppercase, lowercase, number, and special character (@$!%*?&#).'
        )
    return True, ''


def validate_url(url: str) -> tuple[bool, str]:
    if not url or len(url.strip()) < 4:
        return False, 'Please enter a valid URL.'
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            return False, 'Invalid URL format.'
    except Exception:
        return False, 'Invalid URL format.'
    return True, url
