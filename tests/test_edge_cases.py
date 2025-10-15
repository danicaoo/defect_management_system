import unittest
from app import create_app
from models import db
from models.user import User
from models.project import Project
from models.defect import Defect

class EdgeCasesTestCase(unittest.TestCase):
    
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_edge.db'
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            
            user = User(
                email='edge@test.com',
                password='edge123',
                first_name='Edge',
                last_name='Case',
                role='manager'
            )
            
            db.session.add(user)
            db.session.commit()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_empty_database(self):
        """Тест работы с пустой базой данных"""
        with self.app.app_context():
            # Проверяем что нет проектов и дефектов
            self.assertEqual(Project.query.count(), 0)
            self.assertEqual(Defect.query.count(), 0)
            
            # Создаем первый проект
            project = Project(name='First Project')
            db.session.add(project)
            db.session.commit()
            
            self.assertEqual(Project.query.count(), 1)
    
    def test_long_text_handling(self):
        """Тест обработки длинного текста"""
        with self.app.app_context():
            user = User.query.filter_by(email='edge@test.com').first()
            project = Project(name='Test Project')
            db.session.add(project)
            db.session.commit()
            
            # Создаем дефект с очень длинным описанием
            long_description = 'A' * 1000  # 1000 символов
            defect = Defect(
                title='Test with long description',
                description=long_description,
                priority='medium',
                project_id=project.id,
                created_by=user.id
            )
            
            db.session.add(defect)
            db.session.commit()
            
            # Проверяем что дефект сохранен
            saved_defect = Defect.query.filter_by(title='Test with long description').first()
            self.assertIsNotNone(saved_defect)
            self.assertEqual(len(saved_defect.description), 1000)
    
    def test_special_characters(self):
        """Тест обработки специальных символов"""
        with self.app.app_context():
            user = User.query.filter_by(email='edge@test.com').first()
            project = Project(name='Project with спецсимволы')
            db.session.add(project)
            db.session.commit()
            
            # Дефект с специальными символами
            defect = Defect(
                title='Bug with спецсимволы: <>&"\'',
                description='Description with <html> tags & "quotes"',
                priority='high',
                project_id=project.id,
                created_by=user.id
            )
            
            db.session.add(defect)
            db.session.commit()
            
            # Проверяем что данные сохранены корректно
            saved_defect = Defect.query.filter_by(priority='high').first()
            self.assertIsNotNone(saved_defect)
            self.assertIn('спецсимволы', saved_defect.title)
    
    def test_duplicate_emails(self):
        """Тест что email должны быть уникальными"""
        with self.app.app_context():
            # Пытаемся создать пользователя с существующим email
            duplicate_user = User(
                email='edge@test.com',  # Такой же email
                password='password',
                first_name='Duplicate',
                last_name='User'
            )
            
            db.session.add(duplicate_user)
            
            # Должна быть ошибка уникальности
            with self.assertRaises(Exception):
                db.session.commit()
            
            db.session.rollback()
    
    def test_invalid_dates(self):
        """Тест обработки невалидных дат"""
        with self.app.app_context():
            user = User.query.filter_by(email='edge@test.com').first()
            project = Project(name='Date Test Project')
            db.session.add(project)
            db.session.commit()
            
            # Создаем дефект без due_date (должно работать)
            defect = Defect(
                title='Defect without due date',
                description='This defect has no due date',
                priority='medium',
                project_id=project.id,
                created_by=user.id
                # due_date не установлен
            )
            
            db.session.add(defect)
            
            # Должно сохраниться без ошибок
            try:
                db.session.commit()
                saved_defect = Defect.query.filter_by(title='Defect without due date').first()
                self.assertIsNone(saved_defect.due_date)
            except Exception as e:
                self.fail(f"Создание дефекта без due_date вызвало ошибку: {e}")

if __name__ == '__main__':
    unittest.main()
