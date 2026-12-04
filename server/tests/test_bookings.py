import pytest

## Tests Pass
class TestCreateBooking:
    """Tests for POST /api/bookings (the core feature)"""

    def _get_available_showtime(self, client):
        """Helper: find a showtime with available seats."""
        res = client.get('/api/showtimes?future=false')
        showtimes = res.get_json()
        for s in showtimes:
            seat_res = client.get(f'/api/showtimes/{s["id"]}/seats')
            seats = seat_res.get_json()['seats']
            available = [seat for seat in seats if seat['status'] == 'available']
            if len(available) >= 3:
                return s['id'], [available[0]['seat_code'], available[1]['seat_code'], available[2]['seat_code']]
        return None, None

    def test_book_as_guest(self, client):
        """Guests should be able to book at full price."""
        showtime_id, seat_codes = self._get_available_showtime(client)
        if not showtime_id:
            pytest.skip('No available showtimes with seats')

        res = client.post('/api/bookings', json={
            'showtimeId': showtime_id,
            'customerName': 'Guest User',
            'seatCodes': seat_codes
        })
        assert res.status_code == 201
        data = res.get_json()
        assert data['status'] == 'confirmed'
        assert 'booking_ref' in data
        assert data['booking_ref'].startswith('TKT-')
        assert data['seat_count'] == len(seat_codes)
        assert data['discount_percent'] == 0  # Guest = no discount

    def test_book_as_customer_gets_discount(self, client, customer_headers):
        """Registered customers should get 15% discount."""
        showtime_id, seat_codes = self._get_available_showtime(client)
        if not showtime_id:
            pytest.skip('No available showtimes with seats')

        res = client.post('/api/bookings', json={
            'showtimeId': showtime_id,
            'customerName': 'Test Customer',
            'seatCodes': seat_codes
        }, headers=customer_headers)
        assert res.status_code == 201
        data = res.get_json()
        assert data['discount_percent'] == 15
        assert data['discount_amount'] > 0
        assert data['total_price'] < data['base_price']

    def test_book_missing_fields(self, client):
        """Should return 400 if required fields missing."""
        res = client.post('/api/bookings', json={
            'showtimeId': 1
        })
        assert res.status_code == 400

    def test_book_empty_seats(self, client):
        """Should return 400 if no seats selected."""
        res = client.post('/api/bookings', json={
            'showtimeId': 1,
            'customerName': 'Nobody',
            'seatCodes': []
        })
        assert res.status_code == 400

    def test_book_nonexistent_showtime(self, client):
        """Should return 404 for invalid showtime."""
        res = client.post('/api/bookings', json={
            'showtimeId': 99999,
            'customerName': 'Test',
            'seatCodes': ['A1']
        })
        assert res.status_code == 404

    def test_book_nonexistent_seats(self, client):
        """Should return 404 for seats that don't exist."""
        showtime_id, _ = self._get_available_showtime(client)
        if not showtime_id:
            pytest.skip('No available showtimes')

        res = client.post('/api/bookings', json={
            'showtimeId': showtime_id,
            'customerName': 'Test',
            'seatCodes': ['Z99', 'Z98']  # These don't exist
        })
        assert res.status_code == 404

## Tests Pass
class TestDoubleBooking:
    """Tests for concurrency control."""

    def test_cannot_book_same_seat_twice(self, client):
        """Booking an already-booked seat should return 409."""
        # Get available seats
        res = client.get('/api/showtimes?future=false')
        showtimes = res.get_json()
        showtime_id = None
        seat_code = None

        for s in showtimes:
            seat_res = client.get(f'/api/showtimes/{s["id"]}/seats')
            seats = seat_res.get_json()['seats']
            available = [seat for seat in seats if seat['status'] == 'available']
            if len(available) >= 1:
                showtime_id = s['id']
                seat_code = available[0]['seat_code']
                break

        if not showtime_id:
            pytest.skip('No available seats')

        # First booking should succeed
        res1 = client.post('/api/bookings', json={
            'showtimeId': showtime_id,
            'customerName': 'First Person',
            'seatCodes': [seat_code]
        })
        assert res1.status_code == 201

        # Second booking of same seat should fail
        res2 = client.post('/api/bookings', json={
            'showtimeId': showtime_id,
            'customerName': 'Second Person',
            'seatCodes': [seat_code]
        })
        assert res2.status_code == 409
        data = res2.get_json()
        assert 'unavailableSeats' in data
        assert seat_code in data['unavailableSeats']

## Tests Pass
class TestCancelBooking:
    """Tests for PUT /api/bookings/:id/cancel"""

    def test_cancel_booking_as_staff(self, client, auth_headers):
        """Staff should be able to cancel any booking."""
        # Get a confirmed booking
        res = client.get('/api/bookings?status=confirmed', headers=auth_headers)
        bookings = res.get_json()
        if len(bookings) == 0:
            pytest.skip('No confirmed bookings to cancel')

        booking_id = bookings[0]['id']
        res = client.put(f'/api/bookings/{booking_id}/cancel', headers=auth_headers)
        assert res.status_code == 200

    def test_cancel_already_cancelled(self, client, auth_headers):
        """Should return 400 if already cancelled."""
        res = client.get('/api/bookings?status=cancelled', headers=auth_headers)
        bookings = res.get_json()
        if len(bookings) == 0:
            pytest.skip('No cancelled bookings')

        booking_id = bookings[0]['id']
        res = client.put(f'/api/bookings/{booking_id}/cancel', headers=auth_headers)
        assert res.status_code == 400

    def test_cancel_nonexistent(self, client, auth_headers):
        """Should return 404."""
        res = client.put('/api/bookings/99999/cancel', headers=auth_headers)
        assert res.status_code == 404

## Tests Pass
class TestCancelByRef:
    """Tests for PUT /api/bookings/cancel-by-ref"""

    def test_cancel_by_ref_wrong_name(self, client, auth_headers):
        """Should reject if name doesn't match."""
        # Get a booking reference
        res = client.get('/api/bookings?status=confirmed', headers=auth_headers)
        bookings = res.get_json()
        if len(bookings) == 0:
            pytest.skip('No bookings')

        ref = bookings[0]['booking_ref']
        res = client.put('/api/bookings/cancel-by-ref', json={
            'bookingRef': ref,
            'customerName': 'WRONG NAME'
        })
        assert res.status_code == 403

    def test_cancel_by_ref_missing_fields(self, client):
        """Should return 400 if fields missing."""
        res = client.put('/api/bookings/cancel-by-ref', json={})
        assert res.status_code == 400

## Tests Pass
class TestLookupBooking:
    """Tests for GET /api/bookings/ref/:ref"""

    def test_lookup_valid_ref(self, client, auth_headers):
        """Should find booking by reference."""
        res = client.get('/api/bookings', headers=auth_headers)
        bookings = res.get_json()
        if len(bookings) == 0:
            pytest.skip('No bookings')

        ref = bookings[0]['booking_ref']
        res = client.get(f'/api/bookings/ref/{ref}')
        assert res.status_code == 200
        assert res.get_json()['booking_ref'] == ref

    def test_lookup_invalid_ref(self, client):
        """Should return 404 for fake reference."""
        res = client.get('/api/bookings/ref/TKT-FAKEFAKE')
        assert res.status_code == 404