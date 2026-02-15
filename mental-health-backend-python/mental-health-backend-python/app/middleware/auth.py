"""
JWT Authentication utilities
"""
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from app.config import get_config

config = get_config()

def generate_token(user_id: str, role: str, email: str, remember_me: bool = False) -> dict:
    """Generate JWT access and refresh tokens"""
    
    expires_delta = config.JWT_REFRESH_TOKEN_EXPIRES if remember_me else config.JWT_ACCESS_TOKEN_EXPIRES
    
    access_token_payload = {
        'user_id': user_id,
        'role': role,
        'email': email,
        'exp': datetime.utcnow() + expires_delta,
        'iat': datetime.utcnow()
    }
    
    access_token = jwt.encode(
        access_token_payload,
        config.JWT_SECRET_KEY,
        algorithm='HS256'
    )
    
    refresh_token = None
    if remember_me:
        refresh_token_payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + config.JWT_REFRESH_TOKEN_EXPIRES,
            'iat': datetime.utcnow()
        }
        refresh_token = jwt.encode(
            refresh_token_payload,
            config.JWT_REFRESH_SECRET_KEY,
            algorithm='HS256'
        )
    
    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'Bearer'
    }

def verify_token(token: str) -> dict:
    """Verify JWT token and return payload"""
    try:
        payload = jwt.decode(
            token,
            config.JWT_SECRET_KEY,
            algorithms=['HS256']
        )
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def get_token_from_header():
    """Extract token from Authorization header"""
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    
    try:
        token_type, token = auth_header.split(' ')
        if token_type.lower() != 'bearer':
            return None
        return token
    except ValueError:
        return None

def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = get_token_from_header()
        
        if not token:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'NO_TOKEN',
                    'message': 'Access token is required'
                }
            }), 401
        
        payload = verify_token(token)
        
        if not payload:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INVALID_TOKEN',
                    'message': 'Invalid or expired token'
                }
            }), 403
        
        request.user = payload
        
        return f(*args, **kwargs)
    
    return decorated_function

def role_required(*allowed_roles):
    """Decorator to require specific user role(s)"""
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated_function(*args, **kwargs):
            user_role = request.user.get('role')
            
            if user_role not in allowed_roles:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'FORBIDDEN',
                        'message': 'Insufficient permissions'
                    }
                }), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

def doctor_required(f):
    """Decorator to require doctor role"""
    return role_required('doctor')(f)

def patient_required(f):
    """Decorator to require patient role"""
    return role_required('patient')(f)

def authenticated_required(f):
    """Decorator to require any authenticated user"""
    return role_required('doctor', 'patient')(f)
