from flask import Blueprint, jsonify, request
from app.db import get_connection
from app.middleware import require_staff

movies_bp = Blueprint('movies', __name__)


@movies_bp.route('', methods=['GET'])
def get_movies():
    genre = request.args.get('genre')
    active = request.args.get('active', 'true')

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            sql = 'SELECT * FROM movies'
            conds = []
            params = []
            if active != 'false':
                conds.append('is_active = 1')
            if genre:
                conds.append('genre = %s')
                params.append(genre)
            if conds:
                sql += ' WHERE ' + ' AND '.join(conds)
            sql += ' ORDER BY title'
            cur.execute(sql, params)
            rows = cur.fetchall()
        return jsonify(rows)
    finally:
        conn.close()


@movies_bp.route('/genres', methods=['GET'])
def get_genres():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT DISTINCT genre FROM movies WHERE genre != "" ORDER BY genre')
            return jsonify([r['genre'] for r in cur.fetchall()])
    finally:
        conn.close()


@movies_bp.route('/<int:movie_id>', methods=['GET'])
def get_movie(movie_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM movies WHERE id = %s', [movie_id])
            row = cur.fetchone()
        if not row:
            return jsonify({'error': 'Not found'}), 404
        return jsonify(row)
    finally:
        conn.close()

@movies_bp.route('', methods=['POST'])
@require_staff
def create_movie():
    data = request.get_json()
    title = data.get('title')
    genre = data.get('genre')
    duration = data.get('duration')
    if not title or not genre or not duration:
        return jsonify({'error': 'title, genre, duration required'}), 400

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                'INSERT INTO movies (title, genre, duration, rating, description) VALUES (%s, %s, %s, %s, %s)',
                [title, genre, duration, data.get('rating'), data.get('description')]
            )
            conn.commit()
            return jsonify({'id': cur.lastrowid, 'title': title, 'genre': genre}), 201
    finally:
        conn.close()

@movies_bp.route('/<int:movie_id>', methods=['PUT'])
@require_staff
def update_movie(movie_id):
    data = request.get_json()
    fields = []
    values = []
    for key in ['title', 'genre', 'duration', 'rating', 'description', 'is_active']:
        if key in data:
            fields.append(f'{key} = %s')
            values.append(data[key])
    if not fields:
        return jsonify({'error': 'No fields'}), 400

    values.append(movie_id)
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(f'UPDATE movies SET {", ".join(fields)} WHERE id = %s', values)
            conn.commit()
            cur.execute('SELECT * FROM movies WHERE id = %s', [movie_id])
            return jsonify(cur.fetchone())
    finally:
        conn.close()

@movies_bp.route('/<int:movie_id>', methods=['DELETE'])
@require_staff
def delete_movie(movie_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Check if movie has any confirmed bookings
            cur.execute('''
                SELECT COUNT(*) AS cnt FROM tickets t
                JOIN showtimes s ON t.showtime_id = s.id
                WHERE s.movie_id = %s AND t.status = 'confirmed'
            ''', [movie_id])
            row = cur.fetchone()

            if row['cnt'] > 0:
                return jsonify({
                    'error': f'Cannot delete: {row["cnt"]} active booking(s) exist. Deactivate instead, or cancel those bookings first.'
                }), 400

            # Safe to delete — cascades remove showtimes, seats, cancelled tickets
            cur.execute('DELETE FROM movies WHERE id = %s', [movie_id])
            conn.commit()
        return jsonify({'message': 'Permanently deleted'})
    finally:
        conn.close()