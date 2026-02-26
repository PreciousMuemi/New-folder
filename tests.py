"""
Simple test file to verify API endpoints
Run with: python -m pytest tests.py
"""
import json
import pytest
from app import create_app, db
from app.models import User, Tenant, Property

@pytest.fixture
def app():
    """Create test app"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """Test client"""
    return app.test_client()

@pytest.fixture
def auth_token(client):
    """Get auth token"""
    # Register user
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpass123',
        'phone_number': '254712345678',
        'full_name': 'Test User'
    })
    
    # Login
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'testpass123'
    })
    
    return response.json['access_token']

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json['status'] == 'ok'

def test_user_registration(client):
    """Test user registration"""
    response = client.post('/api/auth/register', json={
        'username': 'newuser',
        'email': 'new@example.com',
        'password': 'password123',
        'phone_number': '254712345678',
        'full_name': 'New User'
    })
    
    assert response.status_code == 201
    assert 'user_id' in response.json

def test_user_login(client):
    """Test user login"""
    # Register first
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpass123',
        'phone_number': '254712345678',
        'full_name': 'Test User'
    })
    
    # Login
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'testpass123'
    })
    
    assert response.status_code == 200
    assert 'access_token' in response.json

def test_get_current_user(client, auth_token):
    """Test get current user"""
    response = client.get('/api/auth/me', headers={
        'Authorization': f'Bearer {auth_token}'
    })
    
    assert response.status_code == 200
    assert response.json['username'] == 'testuser'

def test_create_property(client, auth_token):
    """Test property creation"""
    response = client.post('/api/properties/', 
        json={
            'name': 'Test Property',
            'address': '123 Main St',
            'manager_name': 'John Doe',
            'manager_phone': '254712345678',
            'manager_email': 'manager@example.com',
            'total_units': 10
        },
        headers={'Authorization': f'Bearer {auth_token}'}
    )
    
    assert response.status_code == 201
    assert 'property_id' in response.json

def test_get_properties(client, auth_token):
    """Test get properties"""
    response = client.get('/api/properties/', 
        headers={'Authorization': f'Bearer {auth_token}'}
    )
    
    assert response.status_code == 200
    assert 'data' in response.json
