from flask import Blueprint, jsonify, request, g
from app.db import get_connection
from app.config import Config
from app.logger import logger
from app.middleware import optional_auth, require_auth, require_staff
from app.services.email_service import send_confirmation
import random
import string

bookings_bp = Blueprint('bookings', __name__)


def gen_ref():
    chars = string.ascii_uppercase + string.digits
    return 'TKT-' + ''.join(random.choices(chars, k=8))


@bookings_bp.route('', methods=['GET'])
@optional_auth
def get_bookings():
    """Staff sees all bookings.
    Customers see only their own.
    Guest must use /ref/:ref to look up bookings"""
    if not g.user:
        return jsonify({'error': 'Login to view booking history, or use reference lookup'}), 401

    status = request.args.get('status')
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            sql = '''SELECT t.*, m.title AS movie_title, sc.name AS screen_name, sh.start_time AS showtime
                         FROM tickets t JOIN showtimes sh ON t.showtime_id = sh.id
                         JOIN movies m ON sh.movie_id = m.id JOIN screens sc ON sh.screen_id = sc.id'''
            params = []
            conditions = []

            if status:
                conditions.append('t.status = %s')
                params.append(status)

            # Customers only see their own
            if g.user.get('role') != 'staff':
                conditions.append('t.booked_by = %s')
                params.append(g.user['username'])

            if conditions:
                sql += ' WHERE ' + ' AND '.join(conditions)
            sql += ' ORDER BY t.booked_at DESC'
            cur.execute(sql, params)
            rows = cur.fetchall()

        for r in rows:
            for key in ['showtime', 'booked_at', 'cancelled_at']:
                if r.get(key):
                    r[key] = r[key].isoformat()
        return jsonify(rows)
    finally:
        conn.close()


@bookings_bp.route('/<int:ticket_id>', methods=['GET'])
@optional_auth
def get_booking(ticket_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('''SELECT t.*, m.title AS movie_title FROM tickets t
                         JOIN showtimes sh ON t.showtime_id = sh.id
                         JOIN movies m ON sh.movie_id = m.id WHERE t.id = %s''', [ticket_id])
            row = cur.fetchone()
        if not row:
            return jsonify({'error': 'Not found'}), 404
        if row.get('booked_at'):
            row['booked_at'] = row['booked_at'].isoformat()
        return jsonify(row)
    finally:
        conn.close()



@bookings_bp.route('/ref/<ref>', methods=['GET'])
def get_by_ref(ref):
    """Public: anyone can look up a booking by reference (no auth needed)."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('''SELECT t.*, m.title AS movie_title, sc.name AS screen_name, sh.start_time AS showtime
                         FROM tickets t JOIN showtimes sh ON t.showtime_id = sh.id
                         JOIN movies m ON sh.movie_id = m.id JOIN screens sc ON sh.screen_id = sc.id
                         WHERE t.booking_ref = %s''', [ref])
            row = cur.fetchone()
        if not row:
            return jsonify({'error': 'Booking not found. Check your reference code.'}), 404
        for key in ['showtime', 'booked_at', 'cancelled_at']:
            if row.get(key):
                row[key] = row[key].isoformat()
        return jsonify(row)
    finally:
        conn.close()



@bookings_bp.route('', methods=['POST'])
@optional_auth
def create_booking():
    """
    Anyone can book (guest, customer, staff).
    Registered customers get a discount.
    """
    data = request.get_json()
    showtime_id = data.get('showtimeId')
    customer_name = data.get('customerName')
    customer_email = data.get('customerEmail')
    seat_codes = data.get('seatCodes', [])

    if not showtime_id or not customer_name or not seat_codes:
        return jsonify({'error': 'showtimeId, customerName, seatCodes required'}), 400
    if len(seat_codes) == 0:
        return jsonify({'error': 'Select at least one seat'}), 400

    # Determine who is booking and whether discount applies
    if g.user:
        booked_by = g.user['username']
        is_member = g.user.get('role') in ('customer', 'staff')
    else:
        booked_by = 'guest'
        is_member = False

    discount = Config.MEMBER_DISCOUNT if is_member else 0

    logger.info(f'BOOKING ATTEMPT: showtime={showtime_id} name="{customer_name}" seats={seat_codes} by={booked_by} member={is_member}')

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM showtimes WHERE id = %s AND is_active = 1', [showtime_id])
            showtime = cur.fetchone()
            if not showtime:
                return jsonify({'error': 'Showtime not found'}), 404

            # Lock seats
            placeholders = ', '.join(['%s'] * len(seat_codes))
            cur.execute(
                f'SELECT * FROM seats WHERE showtime_id = %s AND seat_code IN ({placeholders}) FOR UPDATE',
                [showtime_id] + seat_codes
            )
            locked = cur.fetchall()

            if len(locked) != len(seat_codes):
                conn.rollback()
                found = {s['seat_code'] for s in locked}
                missing = [c for c in seat_codes if c not in found]
                return jsonify({'error': f'Seats not found: {", ".join(missing)}'}), 404

            taken = [s['seat_code'] for s in locked if s['status'] != 'available']
            if taken:
                conn.rollback()
                logger.warn(f'BOOKING CONFLICT: {taken} (showtime={showtime_id})')
                return jsonify({'error': f'Already taken: {", ".join(taken)}', 'unavailableSeats': taken}), 409

            # Calculate price with discount
            base_price = showtime['price'] * len(seat_codes)
            discount_amount = base_price * discount
            total = base_price - discount_amount

            ref = gen_ref()
            cur.execute(
                '''INSERT INTO tickets (showtime_id, customer_name, customer_email, seat_codes,
                   seat_count, total_price, status, booking_ref, booked_by)
                   VALUES (%s, %s, %s, %s, %s, %s, 'confirmed', %s, %s)''',
                [showtime_id, customer_name, customer_email, ', '.join(seat_codes),
                 len(seat_codes), total, ref, booked_by]
            )
            ticket_id = cur.lastrowid

            cur.execute(
                f'UPDATE seats SET status = "booked", ticket_id = %s WHERE showtime_id = %s AND seat_code IN ({placeholders})',
                [ticket_id, showtime_id] + seat_codes
            )
            conn.commit()

        discount_pct = int(discount * 100)
        logger.info(f'BOOKING SUCCESS: ref={ref} by={booked_by} seats={seat_codes} base=${base_price:.2f} discount={discount_pct}% total=${total:.2f}')

        # Email
        if customer_email:
            try:
                send_confirmation(ref, customer_name, customer_email, ', '.join(seat_codes), total)
            except Exception as e:
                logger.error(f'EMAIL FAIL: {e}')

        return jsonify({
            'id': ticket_id,
            'booking_ref': ref,
            'seat_codes': ', '.join(seat_codes),
            'seat_count': len(seat_codes),
            'base_price': base_price,
            'discount_percent': discount_pct,
            'discount_amount': round(discount_amount, 2),
            'total_price': round(total, 2),
            'status': 'confirmed',
            'is_member': is_member
        }), 201

    except Exception as e:
        conn.rollback()
        logger.error(f'BOOKING ERROR: {e}')
        return jsonify({'error': 'Booking failed'}), 500
    finally:
        conn.close()



@bookings_bp.route('/<int:ticket_id>/cancel', methods=['PUT'])
@optional_auth
def cancel_booking(ticket_id):
    """
    Staff: cancel any booking.
    Customer: cancel their own bookings.
    Guest: cancel via reference (separate endpoint below).
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM tickets WHERE id = %s', [ticket_id])
            ticket = cur.fetchone()
            if not ticket:
                return jsonify({'error': 'Not found'}), 404
            if ticket['status'] == 'cancelled':
                return jsonify({'error': 'Already cancelled'}), 400

            # Permission check
            if g.user:
                if g.user.get('role') != 'staff' and ticket.get('booked_by') != g.user['username']:
                    return jsonify({'error': 'You can only cancel your own bookings'}), 403
            else:
                return jsonify({'error': 'Login to cancel, or use reference cancellation'}), 401

            cur.execute('UPDATE seats SET status = "available", ticket_id = NULL WHERE ticket_id = %s', [ticket_id])
            cur.execute('UPDATE tickets SET status = "cancelled", cancelled_at = NOW() WHERE id = %s', [ticket_id])
            conn.commit()

        logger.info(f'CANCELLED: ref={ticket["booking_ref"]} by={g.user["username"] if g.user else "guest"}')
        return jsonify({'message': 'Cancelled'})
    finally:
        conn.close()


@bookings_bp.route('/cancel-by-ref', methods=['PUT'])
def cancel_by_ref():
    """Guests can cancel using their booking reference + name."""
    data = request.get_json()
    ref = data.get('bookingRef', '').strip()
    name = data.get('customerName', '').strip()

    if not ref or not name:
        return jsonify({'error': 'bookingRef and customerName required'}), 400

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM tickets WHERE booking_ref = %s', [ref])
            ticket = cur.fetchone()
            if not ticket:
                return jsonify({'error': 'Booking not found'}), 404
            if ticket['status'] == 'cancelled':
                return jsonify({'error': 'Already cancelled'}), 400

            # Verify customer name matches
            if ticket['customer_name'].lower() != name.lower():
                return jsonify({'error': 'Name does not match booking'}), 403

            cur.execute('UPDATE seats SET status = "available", ticket_id = NULL WHERE ticket_id = %s', [ticket['id']])
            cur.execute('UPDATE tickets SET status = "cancelled", cancelled_at = NOW() WHERE id = %s', [ticket['id']])
            conn.commit()

        logger.info(f'CANCELLED BY REF: ref={ref} name="{name}"')
        return jsonify({'message': 'Booking cancelled successfully'})
    finally:
        conn.close()

