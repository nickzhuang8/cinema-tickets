import jwt
import os
import hashlib
import hmac
from datetime import datetime, timedelta
from app.db import get_connection


def hash_password(password):
    """Hash password using SHA-256 with salt."""
    salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
    return salt.hex() + ':' + pwd_hash.hex()


def verify_password(password, stored_hash):
    """Verify password against stored hash."""
    try:
        salt_hex, hash_hex = stored_hash.split(':')
        salt = bytes.fromhex(salt_hex)
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return hmac.compare_digest(pwd_hash.hex(), hash_hex)
    except (ValueError, AttributeError):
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
