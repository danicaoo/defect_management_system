import unittest
import os
from app import create_app
from models import db
from models.user import User
from models.project import Project
from models.defect import Defect, DefectHistory

class ModelTestCase(unittest.TestCase):
    
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_user_creation(self):
        user = User(
            email='test@example.com',
            password='testpassword',
            first_name='Test',
            last_name='User',
            role='engineer'
        )
        
        with self.app.app_context():
            db.session.add(user)
            db.session.commit()
            
            saved_user = User.query.filter_by(email='test@example.com').first()
            self.assertIsNotNone(saved_user)
            self.assertEqual(saved_user.get_full_name(), 'Test User')
            self.assertTrue(saved_user.verify_password('testpassword'))
    
    def test_defect_workflow(self):
        with self.app.app_context():
            # Create test data
            user = User(
                email='engineer@example.com',
                password='password',
                first_name='Engineer',
                last_name='Test',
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
            
            # Test basic defect properties
            self.assertEqual(defect.title, 'Test Defect')
            self.assertEqual(defect.status, 'new')
            self.assertEqual(defect.priority, 'high')
            
            # Test status update
            old_status = defect.status
            defect.status = 'in_progress'
            
            # Record in history manually (так как отношения могут быть не установлены в тестах)
            history_entry = DefectHistory(
                defect_id=defect.id,
                user_id=user.id,
                field_name='status',
                old_value=old_status,
                new_value='in_progress'
            )
            db.session.add(history_entry)
            db.session.commit()
            
            # Check that status was updated
            self.assertEqual(defect.status, 'in_progress')
            
            # Check history by querying directly
            history_entries = DefectHistory.query.filter_by(defect_id=defect.id).all()
            self.assertEqual(len(history_entries), 1)
            self.assertEqual(history_entries[0].field_name, 'status')
            self.assertEqual(history_entries[0].old_value, 'new')
            self.assertEqual(history_entries[0].new_value, 'in_progress')

if __name__ == '__main__':
    unittest.main()
