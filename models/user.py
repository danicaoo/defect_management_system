from . import db, login_manager, bcrypt
from flask_login import UserMixin
from datetime import datetime

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='engineer')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships будут установлены позже, чтобы избежать циклических импортов
    
    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def verify_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def can_edit_defect(self, defect):
        if self.role == 'manager':
            return True
        elif self.role == 'engineer':
            return defect.created_by == self.id or defect.assigned_to == self.id
        return False
    
    def can_delete_defect(self, defect):
        return self.role == 'manager' or defect.created_by == self.id

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
