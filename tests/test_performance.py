import unittest
import time
from app import create_app
from models import db
from models.user import User
from models.project import Project
from models.defect import Defect

class PerformanceTestCase(unittest.TestCase):
    
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_performance.db'
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            
            # Создаем тестовые данные для производительности
            user = User(
                email='perf@test.com',
                password='perf123',
                first_name='Performance',
                last_name='Test',
                role='manager'
            )
            
            projects = []
            for i in range(5):
                project = Project(name=f'Project {i+1}')
                projects.append(project)
            
            db.session.add(user)
            db.session.add_all(projects)
            db.session.commit()
            
            # Создаем несколько дефектов для тестирования
            for i in range(20):
                defect = Defect(
                    title=f'Test Defect {i+1}',
                    description=f'Description for defect {i+1}',
                    priority=['low', 'medium', 'high', 'critical'][i % 4],
                    status=['new', 'in_progress', 'on_review', 'closed'][i % 4],
                    project_id=projects[i % 5].id,
                    created_by=user.id
                )
                db.session.add(defect)
            
            db.session.commit()
    
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_query_performance(self):
        """Тест производительности запросов к базе данных"""
        with self.app.app_context():
            start_time = time.time()
            
            # Выполняем серию типичных запросов
            operations = []
            
            # 1. Запрос всех дефектов
            defects = Defect.query.all()
            operations.append(f"Все дефекты: {len(defects)}")
            
            # 2. Запрос с фильтрацией по статусу
            new_defects = Defect.query.filter_by(status='new').all()
            operations.append(f"Новые дефекты: {len(new_defects)}")
            
            # 3. Запрос с фильтрацией по приоритету
            critical_defects = Defect.query.filter_by(priority='critical').all()
            operations.append(f"Критические дефекты: {len(critical_defects)}")
            
            # 4. Запрос с сортировкой
            recent_defects = Defect.query.order_by(Defect.created_at.desc()).limit(10).all()
            operations.append(f"Последние дефекты: {len(recent_defects)}")
            
            # 5. Подсчет статистики
            total_defects = Defect.query.count()
            operations.append(f"Всего дефектов: {total_defects}")
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            print(f"⏱️ Время выполнения {len(operations)} операций: {execution_time:.3f} сек")
            for op in operations:
                print(f"  - {op}")
            
            # Проверяем что производительность приемлемая
            self.assertLess(execution_time, 1.0, 
                          f"Запросы выполняются слишком долго: {execution_time:.3f} сек")
    
    def test_pagination_performance(self):
        """Тест производительности пагинации"""
        with self.app.app_context():
            start_time = time.time()
            
            # Тестируем пагинацию с разными размерами страниц
            page_sizes = [5, 10, 20]
            
            for page_size in page_sizes:
                page_start = time.time()
                defects = Defect.query.paginate(page=1, per_page=page_size, error_out=False)
                page_end = time.time()
                
                page_time = page_end - page_start
                print(f"📄 Пагинация {page_size} записей: {page_time:.3f} сек")
                
                self.assertLess(page_time, 0.1, 
                              f"Пагинация {page_size} записей слишком медленная: {page_time:.3f} сек")
            
            end_time = time.time()
            total_time = end_time - start_time
            
            self.assertLess(total_time, 0.5, 
                          f"Общее время пагинации слишком велико: {total_time:.3f} сек")

if __name__ == '__main__':
    unittest.main()
