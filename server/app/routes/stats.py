from flask import Blueprint, jsonify
from app.db import get_connection
from app.middleware import require_staff

stats_bp = Blueprint('stats', __name__)


@stats_bp.route('', methods=['GET'])
@require_staff
def get_stats():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('''SELECT
                COUNT(*) AS totalBookings,
                SUM(status = 'confirmed') AS confirmedBookings,
                SUM(status = 'cancelled') AS cancelledBookings,
                COALESCE(SUM(CASE WHEN status='confirmed' THEN total_price ELSE 0 END), 0) AS totalRevenue,
                COALESCE(SUM(CASE WHEN status='confirmed' THEN seat_count ELSE 0 END), 0) AS totalSeatsSold
                FROM tickets''')
            row = cur.fetchone()
        return jsonify({
            'totalBookings': row['totalBookings'] or 0,
            'confirmedBookings': row['confirmedBookings'] or 0,
            'cancelledBookings': row['cancelledBookings'] or 0,
            'totalRevenue': float(row['totalRevenue'] or 0),
            'totalSeatsSold': int(row['totalSeatsSold'] or 0)
        })
    finally:
        conn.close()
