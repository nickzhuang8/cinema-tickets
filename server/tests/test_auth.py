import pytest

## all tests pass
class TestLogin:
    def test_login_valid_credentials(self, client, staff_token):
        """Should return token and user info."""
        res = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'admin123'
        })
        assert res.status_code == 200
        data = res.get_json()
        assert 'token' in data
        assert data['user']['role'] == 'staff'

    def test_login_wrong_password(self, client):
        """Should return 401."""
        res = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'wrongpassword'
        })
        assert res.status_code == 401

    def test_login_nonexistent_user(self, client):
        """Should return 401."""
        res = client.post('/api/auth/login', json={
            'username': 'nobody_exists',
            'password': 'anything'
        })
        assert res.status_code == 401

    def test_login_missing_fields(self, client):
        """Should return 400."""
        res = client.post('/api/auth/login', json={})
        assert res.status_code == 400

## all tests pass
class TestRegister:
    def test_register_new_customer(self, client):
        """Should create account and return token."""
        import random
        username = f'user{random.randint(10000, 99999)}'
        res = client.post('/api/auth/register', json={
            'username': username,
            'email': f'{username}@test.com',
            'password': 'password123'
        })
        assert res.status_code == 201
        data = res.get_json()
        assert 'token' in data
        assert data['user']['role'] == 'customer'

    def test_register_duplicate_username(self, client):
        """Should return 409 for duplicate."""
        res = client.post('/api/auth/register', json={
            'username': 'admin',
            'email': 'unique@email.com',
            'password': 'password123'
        })
        assert res.status_code == 409

    def test_register_short_password(self, client):
        """Should return 400 for password < 6 chars."""
        res = client.post('/api/auth/register', json={
            'username': 'shortpw',
            'email': 'short@test.com',
            'password': '12345'
        })
        assert res.status_code == 400

    def test_register_invalid_email(self, client):
        """Should return 400 for invalid email."""
        res = client.post('/api/auth/register', json={
            'username': 'bademail',
            'email': 'notanemail',
            'password': 'password123'
        })
        assert res.status_code == 400

## all tests pass
class TestTokenVerification:
    def test_me_with_valid_token(self, client, auth_headers):
        """Should return user info."""
        res = client.get('/api/auth/me', headers=auth_headers)
        assert res.status_code == 200
        data = res.get_json()
        assert data['username'] == 'admin'
        assert data['role'] == 'staff'

    def test_me_without_token(self, client):
        """Should return 401."""
        res = client.get('/api/auth/me')
        assert res.status_code == 401

    def test_me_with_fake_token(self, client):
        """Should return 401."""
        res = client.get('/api/auth/me', headers={
            'Authorization': 'Bearer fake.token.here'
        })
        assert res.status_code == 401

class TestPermissions:
    ## test fail -- gives 200
    def test_customer_cannot_access_stats(self, client, customer_headers):
        """Stats endpoint should be staff only."""
        res = client.get('/api/stats', headers=customer_headers)
        assert res.status_code == 403

    ## test fail -- gives 200
    def test_guest_cannot_access_stats(self, client):
        """Stats should require auth."""
        res = client.get('/api/stats')
        assert res.status_code == 401

    def test_staff_can_access_stats(self, client, auth_headers):
        """Staff should see stats."""
        res = client.get('/api/stats', headers=auth_headers)
        assert res.status_code == 200
        data = res.get_json()
        assert 'totalRevenue' in data