import jwt
import os
from functools import wraps
from flask import request, jsonify, g


def get_token():
    """Extract JWT token from Authorization header."""
    auth = request.headers.get('Authorization', '')
    if auth.startswith('Bearer '):
        return auth[7:]
    return None


def decode_token(token):
    """Decode and verify JWT token."""
    try:
        secret = os.environ.get('JWT_SECRET', 'default-secret')
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        return payload
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

def load_user():
    """Load user from token if present. Sets g.user or None."""
    token = get_token()
    if token:
        g.user = decode_token(token)
    else:
        g.user = None


def require_auth(f):
    """Decorator: requires any authenticated user."""
    @wraps(f)
    def decorated(*args, **kwargs):
        load_user()
        if not g.user:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated



def require_staff(f):
    """Decorator: requires staff role."""
    @wraps(f)
    def decorated(*args, **kwargs):
        load_user()
        if not g.user:
            return jsonify({'error': 'Authentication required'}), 401
        if g.user.get('role') != 'staff':
            return jsonify({'error': 'Staff access required'}), 403
        return f(*args, **kwargs)
    return decorated



def optional_auth(f):
    """Decorator: attaches user info if token present, but doesnt require it."""
    @wraps(f)
    def decorated(*args, **kwargs):
        load_user()
        return f(*args, **kwargs)
    return decorated

