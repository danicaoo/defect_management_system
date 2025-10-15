import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///defect_management.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Security
    BCRYPT_LOG_ROUNDS = 12
    
    # File upload
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    
    # Roles
    ROLES = {
        'engineer': 'Инженер',
        'manager': 'Менеджер', 
        'observer': 'Наблюдатель'
    }
    
    # Defect statuses
    DEFECT_STATUSES = {
        'new': 'Новая',
        'in_progress': 'В работе',
        'on_review': 'На проверке',
        'closed': 'Закрыта',
        'cancelled': 'Отменена'
    }
    
    # Priorities
    PRIORITIES = {
        'low': 'Низкий',
        'medium': 'Средний',
        'high': 'Высокий',
        'critical': 'Критический'
    }