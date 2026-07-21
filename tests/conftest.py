import pytest
import os
import tempfile
from app import create_app
from app.db import init_db, get_db

@pytest.fixture
def app():
    """Create and configure a clean Flask app instance for each test."""
    db_fd, db_path = tempfile.mkstemp()
    
    app = create_app({
        'TESTING': True,
        'DATABASE_PATH': db_path,
        'SECRET_KEY': 'test-secret-key-fintrack'
    })

    with app.app_context():
        init_db(app)

    yield app

    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    """Helper fixture to register a test user and return JWT Authorization header."""
    res = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'testuser@example.com',
        'password': 'password123'
    })
    token = res.get_json()['token']
    return {'Authorization': f'Bearer {token}'}
