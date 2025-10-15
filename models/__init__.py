from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()

login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

# Импортируем все модели чтобы они зарегистрировались в SQLAlchemy
from .user import User
from .project import Project, ProjectStage
from .defect import Defect, DefectAttachment, DefectHistory
from .comment import Comment
