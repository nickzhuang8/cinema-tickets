import jwt
import os
import hashlib
import hmac
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from app.db import get_connection


def hash_password(password):
    """Hash password using Werkzeug (scrypt), the same format as the seed data."""
    return generate_password_hash(password)


def verify_password(password, stored_hash):
    """Verify password against a Werkzeug hash."""
    try:
        return check_password_hash(stored_hash, password)
    except (ValueError, TypeError, AttributeError):
        return False


def generate_token(user_id, username, role):
    """Generate a JWT token valid for 24 hours."""
    secret = os.environ.get('JWT_SECRET', 'default-secret')
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, secret, algorithm='HS256')


def create_user(username, email, password, role='customer'):
    """Create a new user. Returns user dict or raises error."""
    pwd_hash = hash_password(password)
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                'INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)',
                [username, email, pwd_hash, role]
            )
            conn.commit()
            return {'id': cur.lastrowid, 'username': username, 'email': email, 'role': role}
    finally:
        conn.close()


def authenticate_user(username, password):
    """Verify credentials. Returns user dict or None."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM users WHERE username = %s', [username])
            user = cur.fetchone()

        if not user:
            return None
        if not verify_password(password, user['password_hash']):
            return None

        return {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'role': user['role']
        }
    finally:
        conn.close()
