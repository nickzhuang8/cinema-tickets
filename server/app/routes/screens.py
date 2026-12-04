from flask import Blueprint, jsonify, request
from app.db import get_connection
from app.middleware import require_staff

screens_bp = Blueprint('screens', __name__)


@screens_bp.route('', methods=['GET'])
def get_screens():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM screens ORDER BY name')
            return jsonify(cur.fetchall())
    finally:
        conn.close()


@screens_bp.route('/<int:screen_id>', methods=['GET'])
def get_screen(screen_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM screens WHERE id = %s', [screen_id])
            row = cur.fetchone()
        if not row:
            return jsonify({'error': 'Not found'}), 404
        return jsonify(row)
    finally:
        conn.close()

@screens_bp.route('', methods=['POST'])
@require_staff
def create_screen():
    data = request.get_json()
    name = data.get('name')
    total_rows = data.get('total_rows')
    seats_per_row = data.get('seats_per_row')
    if not name or not total_rows or not seats_per_row:
        return jsonify({'error': 'name, total_rows, seats_per_row required'}), 400

    total_seats = total_rows * seats_per_row
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                'INSERT INTO screens (name, total_rows, seats_per_row, total_seats) VALUES (%s, %s, %s, %s)',
                [name, total_rows, seats_per_row, total_seats]
            )
            conn.commit()
            return jsonify({'id': cur.lastrowid, 'name': name, 'total_seats': total_seats}), 201
    finally:
        conn.close()

@screens_bp.route('/<int:screen_id>', methods=['DELETE'])
@require_staff
def delete_screen(screen_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('DELETE FROM screens WHERE id = %s', [screen_id])
            conn.commit()
        return jsonify({'message': 'Deleted'})
    finally:
        conn.close()
