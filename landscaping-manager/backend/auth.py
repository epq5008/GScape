"""Authentication module for Landscaping Manager."""

import hashlib
import secrets
from datetime import datetime, timedelta
from functools import wraps
from typing import Dict, Any, Optional, Tuple

from flask import request, jsonify
from database import get_db

# Token storage (in production, use Redis or database)
active_tokens = {}


def hash_password(password: str) -> str:
    """Hash a password using SHA-256."""
    salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return f"{salt}${pwd_hash.hex()}"


def verify_password(stored_hash: str, password: str) -> bool:
    """Verify a password against a stored hash."""
    try:
        salt, pwd_hash = stored_hash.split('$')
        provided_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000).hex()
        return provided_hash == pwd_hash
    except (ValueError, AttributeError):
        return False


def generate_token(user_id: int) -> str:
    """Generate a session token for a user."""
    token = secrets.token_urlsafe(32)
    active_tokens[token] = {
        'user_id': user_id,
        'created_at': datetime.now(),
        'expires_at': datetime.now() + timedelta(hours=24)
    }
    return token


def verify_token(token: str) -> Optional[int]:
    """Verify a token and return the user_id if valid."""
    if token not in active_tokens:
        return None
    
    token_data = active_tokens[token]
    
    # Check if token has expired
    if datetime.now() > token_data['expires_at']:
        del active_tokens[token]
        return None
    
    return token_data['user_id']


def revoke_token(token: str) -> bool:
    """Revoke a token."""
    if token in active_tokens:
        del active_tokens[token]
        return True
    return False


def get_current_user(token: str = None) -> Optional[Dict[str, Any]]:
    """Get the current user from a token or from request context."""
    # If no token provided, try to get from request context
    if not token:
        if hasattr(request, 'user'):
            return request.user
        return None
    
    user_id = verify_token(token)
    if not user_id:
        return None
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ? AND is_active = 1', (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def token_required(f):
    """Decorator to require authentication token."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Check for token in headers
        if 'Authorization' in request.headers:
            try:
                token = request.headers['Authorization'].split(' ')[1]
            except IndexError:
                return jsonify({
                    'success': False,
                    'message': 'Invalid authorization header format'
                }), 401
        
        if not token:
            return jsonify({
                'success': False,
                'message': 'Authentication token required'
            }), 401
        
        user = get_current_user(token)
        if not user:
            return jsonify({
                'success': False,
                'message': 'Invalid or expired token'
            }), 401
        
        # Store user in request context
        request.user = user
        request.token = token
        
        return f(*args, **kwargs)
    
    return decorated_function


class UserDB:
    """Database operations for users."""
    
    @staticmethod
    def create_user(username: str, email: str, password: str, 
                   first_name: str, last_name: str, role: str = 'employee') -> Tuple[bool, str, Optional[int]]:
        """Create a new user."""
        # Validate input
        if not username or not email or not password:
            return False, "Username, email, and password are required", None
        
        if len(password) < 8:
            return False, "Password must be at least 8 characters long", None
        
        password_hash = hash_password(password)
        
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (username, email, password_hash, first_name, last_name, role)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (username, email, password_hash, first_name, last_name, role))
                
                return True, "User created successfully", cursor.lastrowid
        
        except Exception as e:
            error_msg = str(e)
            if 'UNIQUE constraint failed' in error_msg:
                if 'username' in error_msg:
                    return False, "Username already exists", None
                elif 'email' in error_msg:
                    return False, "Email already exists", None
            return False, f"Error creating user: {error_msg}", None
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
        """Get a user by username."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
        """Get a user by email."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def get_user(user_id: int) -> Optional[Dict[str, Any]]:
        """Get a user by ID."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
        """Get a user by ID (alias for get_user)."""
        return UserDB.get_user(user_id)
    
    @staticmethod
    def authenticate_user(username: str, password: str) -> Tuple[bool, str, Optional[int]]:
        """Authenticate a user and return success, message, and user_id."""
        user = UserDB.get_user_by_username(username)
        
        if not user:
            return False, "Invalid username or password", None
        
        if not user['is_active']:
            return False, "Account is inactive", None
        
        if not verify_password(user['password_hash'], password):
            return False, "Invalid username or password", None
        
        # Update last login
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'UPDATE users SET last_login = ? WHERE user_id = ?',
                    (datetime.now(), user['user_id'])
                )
        except Exception:
            pass  # Don't fail login if we can't update last_login
        
        return True, "Authentication successful", user['user_id']
    
    @staticmethod
    def update_user(user_id: int, **kwargs) -> bool:
        """Update user information."""
        allowed_fields = {'first_name', 'last_name', 'email', 'role'}
        
        fields_to_update = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not fields_to_update:
            return False
        
        # Add updated_at timestamp
        fields_to_update['updated_at'] = datetime.now()
        
        set_clause = ', '.join([f'{k} = ?' for k in fields_to_update.keys()])
        values = list(fields_to_update.values()) + [user_id]
        
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    f'UPDATE users SET {set_clause} WHERE user_id = ?',
                    values
                )
                return cursor.rowcount > 0
        except Exception:
            return False
    
    @staticmethod
    def deactivate_user(user_id: int) -> bool:
        """Deactivate a user account."""
        try:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'UPDATE users SET is_active = 0, updated_at = ? WHERE user_id = ?',
                    (datetime.now(), user_id)
                )
                return cursor.rowcount > 0
        except Exception:
            return False
    
    @staticmethod
    def get_all_users() -> list:
        """Get all active users."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT user_id, username, email, first_name, last_name, role, created_at, last_login FROM users WHERE is_active = 1 ORDER BY created_at DESC')
            return [dict(row) for row in cursor.fetchall()]
