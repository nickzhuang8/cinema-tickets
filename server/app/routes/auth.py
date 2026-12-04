from flask import Blueprint, jsonify, request, g
from app.services.auth_service import create_user, authenticate_user, generate_token
from app.middleware import require_auth, require_staff
from app.logger import logger
from app.db import get_connection

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new customer account."""
    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'error': 'username, email, and password required'}), 400

    if len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    if '@' not in email:
        return jsonify({'error': 'Invalid email format'}), 400

    try:
        user = create_user(username, email, password, role='customer')
        token = generate_token(user['id'], user['username'], user['role'])
        logger.info(f'USER REGISTERED: {username} (customer)')
        return jsonify({
            'token': token,
            'user': {'id': user['id'], 'username': user['username'], 'email': user['email'], 'role': user['role']}
        }), 201
    except Exception as e:
        if 'Duplicate' in str(e):
            return jsonify({'error': 'Username or email already exists'}), 409
        logger.error(f'REGISTER ERROR: {e}')
        return jsonify({'error': 'Registration failed'}), 500


@auth_bp.route('/register/staff', methods=['POST'])
@require_staff
def register_staff():
    """Register a new staff account (only existing staff can do this)."""
    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'error': 'username, email, and password required'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    try:
        user = create_user(username, email, password, role='staff')
        logger.info(f'STAFF REGISTERED: {username} (by {g.user["username"]})')
        return jsonify({'user': user}), 201
    except Exception as e:
        if 'Duplicate' in str(e):
            return jsonify({'error': 'Username or email already exists'}), 409
        return jsonify({'error': 'Registration failed'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login and receive JWT token."""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    user = authenticate_user(username, password)
    if not user:
        logger.warn(f'LOGIN FAILED: {username}')
        return jsonify({'error': 'Invalid username or password'}), 401

    token = generate_token(user['id'], user['username'], user['role'])
    logger.info(f'LOGIN SUCCESS: {username} ({user["role"]})')

    return jsonify({
        'token': token,
        'user': user
    })


@auth_bp.route('/me', methods=['GET'])
@require_auth
def get_me():
    """Get current user info from token."""
    return jsonify({
        'user_id': g.user['user_id'],
        'username': g.user['username'],
        'role': g.user['role']
    })

@auth_bp.route('/seed-staff', methods=['POST'])
def seed_staff():
    """One-time route to create the first staff account.
    Disable this in production after first use."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT COUNT(*) AS cnt FROM users WHERE role = "staff"')
            count = cur.fetchone()['cnt']
        if count > 0:
            return jsonify({'error': 'Staff already exists. Use /register/staff instead.'}), 400
    finally:
        conn.close()

    try:
        user = create_user('admin', 'admin@cinema.local', 'admin123', role='staff')
        token = generate_token(user['id'], user['username'], user['role'])
        logger.info('SEED: Default staff account created (admin/admin123)')
        return jsonify({
            'message': 'Staff account created',
            'username': 'admin',
            'password': 'admin123',
            'token': token
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
