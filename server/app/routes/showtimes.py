from flask import Blueprint, jsonify, request
from app.db import get_connection
from app.middleware import require_staff

showtimes_bp = Blueprint('showtimes', __name__)


@showtimes_bp.route('', methods=['GET'])
def get_showtimes():
    future = request.args.get('future', 'true')
    movie_id = request.args.get('movie_id')
    screen_id = request.args.get('screen_id')

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            sql = '''SELECT s.*, m.title AS movie_title, m.genre, m.duration, m.rating,
                     sc.name AS screen_name, sc.total_rows, sc.seats_per_row,
                     (SELECT COUNT(*) FROM seats WHERE seats.showtime_id = s.id AND seats.status = 'available') AS available_seats,
                     (SELECT COUNT(*) FROM seats WHERE seats.showtime_id = s.id) AS total_seats
                     FROM showtimes s
                     JOIN movies m ON s.movie_id = m.id
                     JOIN screens sc ON s.screen_id = sc.id
                     WHERE s.is_active = 1'''
            params = []
            if future != 'false':
                sql += ' AND s.start_time >= NOW()'
            if movie_id:
                sql += ' AND s.movie_id = %s'
                params.append(int(movie_id))
            if screen_id:
                sql += ' AND s.screen_id = %s'
                params.append(int(screen_id))
            sql += ' ORDER BY s.start_time'
            cur.execute(sql, params)
            rows = cur.fetchall()

        for r in rows:
            if r.get('start_time'):
                r['start_time'] = r['start_time'].isoformat()
        return jsonify(rows)
    finally:
        conn.close()


@showtimes_bp.route('/<int:showtime_id>', methods=['GET'])
def get_showtime(showtime_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('''SELECT s.*, m.title AS movie_title, m.genre, m.duration, m.rating,
                         sc.name AS screen_name, sc.total_rows, sc.seats_per_row
                         FROM showtimes s JOIN movies m ON s.movie_id = m.id
                         JOIN screens sc ON s.screen_id = sc.id WHERE s.id = %s''', [showtime_id])
            row = cur.fetchone()
        if not row:
            return jsonify({'error': 'Not found'}), 404
        if row.get('start_time'):
            row['start_time'] = row['start_time'].isoformat()
        return jsonify(row)
    finally:
        conn.close()


@showtimes_bp.route('/<int:showtime_id>/seats', methods=['GET'])
def get_seats(showtime_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('''SELECT s.*, m.title AS movie_title, m.genre, m.duration, m.rating,
                         sc.name AS screen_name, sc.total_rows, sc.seats_per_row
                         FROM showtimes s JOIN movies m ON s.movie_id = m.id
                         JOIN screens sc ON s.screen_id = sc.id WHERE s.id = %s''', [showtime_id])
            showtime = cur.fetchone()
            if not showtime:
                return jsonify({'error': 'Not found'}), 404
            if showtime.get('start_time'):
                showtime['start_time'] = showtime['start_time'].isoformat()

            cur.execute('SELECT * FROM seats WHERE showtime_id = %s ORDER BY row_letter, seat_number', [showtime_id])
            seats = cur.fetchall()
        return jsonify({'showtime': showtime, 'seats': seats})
    finally:
        conn.close()


@showtimes_bp.route('', methods=['POST'])
@require_staff
def create_showtime():
    data = request.get_json()
    movie_id = data.get('movie_id')
    screen_id = data.get('screen_id')
    start_time = data.get('start_time')
    price = data.get('price')

    if not movie_id or not screen_id or not start_time or not price:
        return jsonify({'error': 'movie_id, screen_id, start_time, price required'}), 400

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Get screen layout
            cur.execute('SELECT * FROM screens WHERE id = %s', [screen_id])
            screen = cur.fetchone()
            if not screen:
                return jsonify({'error': 'Screen not found'}), 404

            # Create showtime
            cur.execute(
                'INSERT INTO showtimes (movie_id, screen_id, start_time, price, is_active) VALUES (%s, %s, %s, %s, 1)',
                [movie_id, screen_id, start_time, price]
            )
            showtime_id = cur.lastrowid

            # Generate seats
            seat_data = []
            for r in range(screen['total_rows']):
                letter = chr(65 + r)
                for s in range(1, screen['seats_per_row'] + 1):
                    seat_data.append((showtime_id, letter, s, f'{letter}{s}', 'available'))

            cur.executemany(
                'INSERT INTO seats (showtime_id, row_letter, seat_number, seat_code, status) VALUES (%s, %s, %s, %s, %s)',
                seat_data
            )
            conn.commit()

        return jsonify({'id': showtime_id, 'seats_generated': len(seat_data)}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@showtimes_bp.route('/<int:showtime_id>', methods=['DELETE'])
@require_staff
def delete_showtime(showtime_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('DELETE FROM showtimes WHERE id = %s', [showtime_id])
            conn.commit()
        return jsonify({'message': 'Deleted'})
    finally:
        conn.close()
