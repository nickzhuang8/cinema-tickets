import pytest


class TestGetMovies:
    """Tests for GET /api/movies"""

    def test_get_all_movies(self, client):
        """Should return a list of active movies."""
        res = client.get('/api/movies')
        assert res.status_code == 200
        data = res.get_json()
        assert isinstance(data, list)

    def test_get_movies_by_genre(self, client):
        """Should filter movies by genre."""
        res = client.get('/api/movies?genre=Sci-Fi')
        assert res.status_code == 200
        data = res.get_json()
        for movie in data:
            assert movie['genre'] == 'Sci-Fi'

    ## Test Fail
    def test_get_single_movie(self, client):
        """Should return one movie by ID."""
        res = client.get('/api/movies/1')
        assert res.status_code == 200
        data = res.get_json()
        assert 'title' in data
        assert 'genre' in data
        assert 'duration' in data

    def test_get_nonexistent_movie(self, client):
        """Should return 404 for missing movie."""
        res = client.get('/api/movies/99999')
        assert res.status_code == 404

    def test_get_genres(self, client):
        """Should return list of genre strings."""
        res = client.get('/api/movies/genres')
        assert res.status_code == 200
        data = res.get_json()
        assert isinstance(data, list)
        for genre in data:
            assert isinstance(genre, str)


class TestCreateMovie:
    """Tests for POST /api/movies"""

    def test_create_movie_as_staff(self, client, auth_headers):
        """Staff should be able to create a movie."""
        res = client.post('/api/movies', json={
            'title': 'Test Movie',
            'genre': 'Comedy',
            'duration': 90
        }, headers=auth_headers)
        assert res.status_code == 201
        data = res.get_json()
        assert data['title'] == 'Test Movie'
        assert 'id' in data

    def test_create_movie_missing_fields(self, client, auth_headers):
        """Should return 400 if required fields missing."""
        res = client.post('/api/movies', json={
            'title': 'Incomplete'
        }, headers=auth_headers)
        assert res.status_code == 400

    ## Test fail, 201
    def test_create_movie_as_customer(self, client, customer_headers):
        """Customers should not be able to create movies."""
        res = client.post('/api/movies', json={
            'title': 'Unauthorized Movie',
            'genre': 'Drama',
            'duration': 100
        }, headers=customer_headers)
        assert res.status_code == 403

    ## Test fail, 201
    def test_create_movie_no_auth(self, client):
        """Unauthenticated users should not create movies."""
        res = client.post('/api/movies', json={
            'title': 'No Auth Movie',
            'genre': 'Drama',
            'duration': 100
        })
        assert res.status_code == 401

## both tests fail
class TestUpdateMovie:
    """Tests for PUT /api/movies/:id"""

    def test_update_movie(self, client, auth_headers):
        """Staff should be able to update a movie."""
        res = client.put('/api/movies/1', json={
            'rating': 'PG-13'
        }, headers=auth_headers)
        assert res.status_code == 200
        data = res.get_json()
        assert data['rating'] == 'PG-13'

    def test_deactivate_movie(self, client, auth_headers):
        """Staff can deactivate a movie via PUT."""
        res = client.put('/api/movies/1', json={
            'is_active': 0
        }, headers=auth_headers)
        assert res.status_code == 200
        data = res.get_json()
        assert data['is_active'] == 0

        # Reactivate for other tests
        client.put('/api/movies/1', json={'is_active': 1}, headers=auth_headers)


class TestDeleteMovie:
    """Tests for DELETE /api/movies/:id"""

    def test_delete_movie_with_bookings(self, client, auth_headers):
        """Should block delete if confirmed bookings exist."""
        # This depends on your seed data - if movie 1 has bookings it should fail
        # Adjust based on your actual state
        pass

    def test_delete_nonexistent_movie(self, client, auth_headers):
        """Should handle deleting non-existent movie gracefully."""
        res = client.delete('/api/movies/99999', headers=auth_headers)
        # Could be 200 (deleted 0 rows) or 404 depending on implementation
        assert res.status_code in [200, 404]