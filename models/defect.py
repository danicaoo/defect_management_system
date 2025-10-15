from . import db
from datetime import datetime

class Defect(db.Model):
    __tablename__ = 'defects'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default='medium')
    status = db.Column(db.String(20), nullable=False, default='new')
    
    # Foreign keys
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('project_stages.id'))
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Dates
    due_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def update_status(self, new_status, user_id, comment=None):
        old_status = self.status
        self.status = new_status
        
        # Record in history
        history_entry = DefectHistory(
            defect_id=self.id,
            user_id=user_id,
            field_name='status',
            old_value=old_status,
            new_value=new_status
        )
        db.session.add(history_entry)
        
        # Add comment if provided
        if comment:
            from .comment import Comment  # Импортируем здесь чтобы избежать циклических импортов
            comment_entry = Comment(
                defect_id=self.id,
                user_id=user_id,
                text=comment
            )
            db.session.add(comment_entry)

class DefectAttachment(db.Model):
    __tablename__ = 'defect_attachments'
    
    id = db.Column(db.Integer, primary_key=True)
    defect_id = db.Column(db.Integer, db.ForeignKey('defects.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class DefectHistory(db.Model):
    __tablename__ = 'defect_history'
    
    id = db.Column(db.Integer, primary_key=True)
    defect_id = db.Column(db.Integer, db.ForeignKey('defects.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    field_name = db.Column(db.String(50), nullable=False)
    old_value = db.Column(db.Text)
    new_value = db.Column(db.Text)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)
