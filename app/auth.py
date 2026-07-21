import jwt
import datetime
import re
from functools import wraps
from flask import Blueprint, request, jsonify, g, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from app.db import query_db, execute_db

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

EMAIL_REGEX = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

def generate_jwt_token(user_id, username):
    """Generates a JWT auth token valid for 24 hours."""
    secret = current_app.config.get('SECRET_KEY', 'default_secret_key')
    payload = {
        'user_id': user_id,
        'username': username,
        'exp': datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1),
        'iat': datetime.datetime.now(datetime.timezone.utc)
    }
    return jwt.encode(payload, secret, algorithm='HS256')

def decode_jwt_token(token):
    """Decodes a JWT token."""
    secret = current_app.config.get('SECRET_KEY', 'default_secret_key')
    try:
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def login_required(f):
    """Decorator to enforce JWT token authorization on API endpoints."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid Authorization header'}), 401
        
        token = auth_header.split(' ')[1]
        payload = decode_jwt_token(token)
        if not payload:
            return jsonify({'error': 'Token has expired or is invalid'}), 401
        
        user = query_db("SELECT id, username, email, created_at FROM users WHERE id = ?", (payload['user_id'],), one=True)
        if not user:
            return jsonify({'error': 'Authenticated user no longer exists'}), 401
        
        g.user = user
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user account."""
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not username or len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters long'}), 400
    
    if not email or not re.match(EMAIL_REGEX, email):
        return jsonify({'error': 'Valid email address is required'}), 400

    if not password or len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters long'}), 400

    # Check for existing username or email
    existing_user = query_db("SELECT id FROM users WHERE username = ? OR email = ?", (username, email), one=True)
    if existing_user:
        return jsonify({'error': 'Username or email already registered'}), 409

    hashed_pw = generate_password_hash(password)
    user_id, _ = execute_db("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)", (username, email, hashed_pw))

    token = generate_jwt_token(user_id, username)
    user = query_db("SELECT id, username, email, created_at FROM users WHERE id = ?", (user_id,), one=True)

    return jsonify({
        'message': 'User registered successfully',
        'token': token,
        'user': user
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate existing user and return JWT token."""
    data = request.get_json() or {}
    email_or_user = data.get('email', '').strip()
    password = data.get('password', '')

    if not email_or_user or not password:
        return jsonify({'error': 'Email/username and password are required'}), 400

    user = query_db("SELECT * FROM users WHERE email = ? OR username = ?", (email_or_user.lower(), email_or_user), one=True)
    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'error': 'Invalid credentials'}), 401

    token = generate_jwt_token(user['id'], user['username'])
    user_data = {'id': user['id'], 'username': user['username'], 'email': user['email'], 'created_at': user['created_at']}

    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': user_data
    }), 200

@auth_bp.route('/me', methods=['GET'])
@login_required
def me():
    """Get profile of current authenticated user."""
    return jsonify({'user': g.user}), 200
