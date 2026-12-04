import pytest


class TestShowtimes:
    def test_get_showtimes(self, client):
        res = client.get('/api/showtimes')
        assert res.status_code == 200
        data = res.get_json()
        assert isinstance(data, list)

    def test_get_all_showtimes_including_past(self, client):
        res = client.get('/api/showtimes?future=false')
        assert res.status_code == 200
        data = res.get_json()
        assert isinstance(data, list)

    def test_get_showtime_by_id(self, client):
        # Get any showtime first
        all_res = client.get('/api/showtimes?future=false')
        showtimes = all_res.get_json()
        if len(showtimes) == 0:
            return  # Skip if no showtimes exist

        showtime_id = showtimes[0]['id']
        res = client.get(f'/api/showtimes/{showtime_id}')
        assert res.status_code == 200
        data = res.get_json()
        assert 'movie_title' in data
        assert 'screen_name' in data
        assert 'price' in data

    def test_get_seats_for_showtime(self, client):
        all_res = client.get('/api/showtimes?future=false')
        showtimes = all_res.get_json()
        if len(showtimes) == 0:
            return

        showtime_id = showtimes[0]['id']
        res = client.get(f'/api/showtimes/{showtime_id}/seats')
        assert res.status_code == 200
        data = res.get_json()
        assert 'showtime' in data
        assert 'seats' in data
        assert isinstance(data['seats'], list)


    ## test fail, 500
    def test_create_showtime_generates_seats(self, client, auth_headers):
        """Creating a showtime should auto-generate seats."""
        # First, get a valid movie ID
        movies_res = client.get('/api/movies')
        movies = movies_res.get_json()
        if len(movies) == 0:
            pytest.skip('No movies exist')

        movie_id = movies[0]['id']

        res = client.post('/api/showtimes', json={
            'movie_id': movie_id,
            'screen_id': 1,
            'start_time': '2027-01-01T19:00:00',
            'price': 15.00
        }, headers=auth_headers)
        print(res.get_json())
        assert res.status_code == 201
        data = res.get_json()
        assert 'seats_generated' in data
        assert data['seats_generated'] > 0


    def test_create_showtime_no_auth(self, client):
        res = client.post('/api/showtimes', json={
            'movie_id': 1,
            'screen_id': 1,
            'start_time': '2027-01-01T20:00:00',
            'price': 12.00
        })
        assert res.status_code == 401

    def test_get_nonexistent_showtime(self, client):
        res = client.get('/api/showtimes/99999')
        assert res.status_code == 404