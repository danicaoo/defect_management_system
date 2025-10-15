import os
import socket
from flask import Flask, render_template
from flask_login import login_required, current_user
from models import db, login_manager, bcrypt
from config import Config

def find_free_port():
    """Находит свободный порт начиная с 5000"""
    port = 5000
    while True:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('', port))
                return port
            except OSError:
                port += 1

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.projects import projects_bp
    from routes.defects import defects_bp
    from routes.reports import reports_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(defects_bp)
    app.register_blueprint(reports_bp)
    
    @app.route('/')
    @login_required
    def index():
        return render_template('index.html')
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        try:
            # Импортируем здесь, чтобы избежать циклических импортов
            from models.defect import Defect
            from models.project import Project
            
            # Basic statistics for dashboard
            total_projects = Project.query.count()
            total_defects = Defect.query.count()
            
            # Defects by status for current user
            if current_user.role == 'engineer':
                user_defects = Defect.query.filter_by(assigned_to=current_user.id)
            elif current_user.role == 'manager':
                user_defects = Defect.query
            else:  # observer
                user_defects = Defect.query
                
            defects_by_status = {}
            for status in Config.DEFECT_STATUSES.keys():
                defects_by_status[status] = user_defects.filter_by(status=status).count()
            
            # Recent defects
            recent_defects = Defect.query.order_by(Defect.created_at.desc()).limit(5).all()
            
            return render_template('dashboard.html',
                                 total_projects=total_projects,
                                 total_defects=total_defects,
                                 defects_by_status=defects_by_status,
                                 recent_defects=recent_defects)
        except Exception as e:
            # Если таблиц еще нет, показываем пустой дашборд
            return render_template('dashboard.html',
                                 total_projects=0,
                                 total_defects=0,
                                 defects_by_status={},
                                 recent_defects=[])
    
    @app.context_processor
    def utility_processor():
        def get_status_color(status):
            colors = {
                'new': 'secondary',
                'in_progress': 'primary',
                'on_review': 'warning',
                'closed': 'success',
                'cancelled': 'danger'
            }
            return colors.get(status, 'secondary')
        
        def get_priority_color(priority):
            colors = {
                'low': 'success',
                'medium': 'warning',
                'high': 'orange',
                'critical': 'danger'
            }
            return colors.get(priority, 'secondary')
        
        return dict(
            get_status_color=get_status_color,
            get_priority_color=get_priority_color,
            config=Config
        )
    
    # Обработчик ошибок для отката сессии
    @app.teardown_request
    def teardown_request(exception=None):
        if exception:
            db.session.rollback()
        db.session.remove()
    
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        if exception:
            db.session.rollback()
        db.session.remove()
    
    return app

if __name__ == '__main__':
    app = create_app()
    
    with app.app_context():
        print("Создание таблиц базы данных...")
        # Создаем все таблицы
        db.create_all()
        
        # Устанавливаем отношения
        try:
            from models.relationships import setup_relationships
            setup_relationships()
            print("Отношения установлены успешно!")
        except Exception as e:
            print(f"Ошибка при установке отношений: {e}")
        
        print("Таблицы созданы успешно!")
        
        # Create default admin user if doesn't exist
        from models.user import User
        admin = User.query.filter_by(email='admin@systemcontrol.ru').first()
        if not admin:
            admin = User(
                email='admin@systemcontrol.ru',
                password='admin123',
                first_name='Администратор',
                last_name='Системы',
                role='manager'
            )
            db.session.add(admin)
            db.session.commit()
            print("Создан пользователь по умолчанию: admin@systemcontrol.ru / admin123")
        else:
            print("Пользователь admin уже существует")
    
    # Находим свободный порт
    port = find_free_port()
    print(f"Запуск приложения на порту {port}...")
    print(f"Откройте в браузере: http://localhost:{port}")
    print(f"Или для быстрого входа: http://localhost:{port}/auth/simple-login")
    
    app.run(debug=True, host='0.0.0.0', port=port)
