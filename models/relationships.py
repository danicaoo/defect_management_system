from . import db
from .user import User
from .defect import Defect, DefectHistory, DefectAttachment
from .project import Project, ProjectStage
from .comment import Comment

def setup_relationships():
    """Устанавливаем отношения после того как все модели импортированы"""
    
    # User relationships
    User.created_defects = db.relationship(
        'Defect', 
        backref='creator', 
        lazy=True, 
        foreign_keys='Defect.created_by'
    )
    User.assigned_defects = db.relationship(
        'Defect', 
        backref='assignee', 
        lazy=True,
        foreign_keys='Defect.assigned_to'
    )
    User.comments = db.relationship('Comment', backref='author', lazy=True)
    User.history_entries = db.relationship('DefectHistory', backref='user', lazy=True)
    
    # Defect relationships
    Defect.comments = db.relationship('Comment', backref='defect', lazy=True, cascade='all, delete-orphan')
    Defect.attachments = db.relationship('DefectAttachment', backref='defect', lazy=True, cascade='all, delete-orphan')
    Defect.history = db.relationship('DefectHistory', backref='defect', lazy=True, cascade='all, delete-orphan')
    
    # Project relationships
    Project.defects = db.relationship('Defect', backref='project', lazy=True, cascade='all, delete-orphan')
    Project.stages = db.relationship('ProjectStage', backref='project', lazy=True, cascade='all, delete-orphan')
    
    # ProjectStage relationships
    ProjectStage.defects = db.relationship('Defect', backref='stage', lazy=True)
