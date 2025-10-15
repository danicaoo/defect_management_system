import unittest
from app import create_app
from models import db
from models.user import User
from models.project import Project

class IntegrationTestCase(unittest.TestCase):
    
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_integration.db'
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            
            # Create test user and project
            user = User(
                email='test@example.com',
                password='testpass',
                first_name='Test',
                last_name='User',
                role='manager'  # Менеджер может создавать проекты
            )
            
            project = Project(
                name='Test Project',
                description='Test Description'
            )
            
            db.session.add_all([user, project])
            db.session.commit()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_defect_creation_flow(self):
        # Login
        response = self.client.post('/auth/login', data={
            'email': 'test@example.com',
            'password': 'testpass'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        
        # Create defect (используем существующий проект)
        response = self.client.post('/defects/create', data={
            'title': 'Integration Test Defect',
            'description': 'Test defect description',
            'priority': 'high',
            'project_id': 1  # ID созданного проекта
        }, follow_redirects=True)
        
        # Проверяем что редирект произошел (код 200 после редиректа)
        self.assertEqual(response.status_code, 200)
        
        # Проверяем что дефект создан (ищем заголовок в ответе)
        self.assertIn(b'Integration Test Defect', response.data)

if __name__ == '__main__':
    unittest.main()
