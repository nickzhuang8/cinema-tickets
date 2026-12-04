import pytest
import os
import sys

# Add server directory to path so imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Load env
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', '.env'))

from server.app import create_app
from server.app.db import get_connection

@pytest.fixture(autouse=True)
def set_test_db():
    os.environ['DB_NAME'] = 'cinema_tickets_test'

@pytest.fixture
def app():
    """Create the Flask app for testing."""
    application = create_app()
    application.config['TESTING'] = True
    return application


@pytest.fixture
def client(app):
    """Create a test client (simulates HTTP requests without running the server)."""
    return app.test_client()


@pytest.fixture
def staff_token(client):
    """Get a staff JWT token for authenticated requests."""
    # Try to login as admin
    res = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'admin123'
    })
    if res.status_code == 200:
        return res.get_json()['token']

    # If admin doesn't exist, seed it
    client.post('/api/auth/seed-staff')
    res = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'admin123'
    })
    return res.get_json()['token']


@pytest.fixture
def customer_token(client):
    """Get a customer JWT token."""
    # Register a test customer
    res = client.post('/api/auth/register', json={
        'username': 'testcustomer',
        'email': 'test@example.com',
        'password': 'test123'
    })
    if res.status_code == 201:
        return res.get_json()['token']

    # Already exists, just login
    res = client.post('/api/auth/login', json={
        'username': 'testcustomer',
        'password': 'test123'
    })
    return res.get_json()['token']


@pytest.fixture
def auth_headers(staff_token):
    """Convenience: headers dict with staff token."""
    return {'Authorization': f'Bearer {staff_token}'}


@pytest.fixture
def customer_headers(customer_token):
    """Convenience: headers dict with customer token."""
    return {'Authorization': f'Bearer {customer_token}'}