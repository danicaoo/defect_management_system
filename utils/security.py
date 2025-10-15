import re
from flask import request
from functools import wraps

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def sanitize_input(text):
    """Basic input sanitization to prevent XSS"""
    if not text:
        return text
        
    # Remove potentially dangerous tags
    dangerous_tags = ['<script>', '</script>', '<iframe>', '</iframe>', 'javascript:']
    sanitized = text
    for tag in dangerous_tags:
        sanitized = sanitized.replace(tag, '')
    
    return sanitized

def manager_required(f):
    """Decorator to require manager role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'manager':
            return jsonify({'error': 'Требуются права менеджера'}), 403
        return f(*args, **kwargs)
    return decorated_function

def engineer_or_manager_required(f):
    """Decorator to require engineer or manager role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['engineer', 'manager']:
            return jsonify({'error': 'Требуются права инженера или менеджера'}), 403
        return f(*args, **kwargs)
    return decorated_function