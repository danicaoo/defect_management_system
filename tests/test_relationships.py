import unittest
from app import create_app
from models import db
from models.user import User
from models.project import Project
from models.defect import Defect, DefectHistory
from models.relationships import setup_relationships

class RelationshipsTestCase(unittest.TestCase):
    
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_relationships.db'
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            # Устанавливаем отношения для этого теста
            setup_relationships()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_defect_history_relationship(self):
        """Тест что отношение history работает после установки"""
        with self.app.app_context():
            # Create test data
            user = User(
                email='test@example.com',
                password='password',
                first_name='Test',
                last_name='User',
                role='engineer'
            )
            
            project = Project(name='Test Project')
            
            db.session.add_all([user, project])
            db.session.commit()
            
            # Create defect
            defect = Defect(
                title='Test Defect',
                description='Test Description',
                priority='high',
                project_id=project.id,
                created_by=user.id
            )
            
            db.session.add(defect)
            db.session.commit()
            
            # Create history entry
            history_entry = DefectHistory(
                defect_id=defect.id,
                user_id=user.id,
                field_name='status',
                old_value='new',
                new_value='in_progress'
            )
            db.session.add(history_entry)
            db.session.commit()
            
            # Test that relationship works
            self.assertTrue(hasattr(defect, 'history'), "Defect should have history relationship")
            self.assertEqual(len(defect.history), 1)
            self.assertEqual(defect.history[0].field_name, 'status')

if __name__ == '__main__':
    unittest.main()
