from flask import Blueprint, render_template, request, send_file, jsonify
from flask_login import login_required, current_user
from models.defect import Defect
from models.project import Project
from models.user import User
from utils.export import generate_defects_report_old
from datetime import datetime, timedelta

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/reports')
@login_required
def reports_dashboard():
    # Базовая статистика
    total_defects = Defect.query.count()
    total_projects = Project.query.count()
    
    # Дефекты по статусам
    defects_by_status = {}
    for status in ['new', 'in_progress', 'on_review', 'closed', 'cancelled']:
        defects_by_status[status] = Defect.query.filter_by(status=status).count()
    
    # Дефекты по приоритетам
    defects_by_priority = {}
    for priority in ['low', 'medium', 'high', 'critical']:
        defects_by_priority[priority] = Defect.query.filter_by(priority=priority).count()
    
    # Последние 30 дней
    thirty_days_ago = datetime.now() - timedelta(days=30)
    recent_defects = Defect.query.filter(Defect.created_at >= thirty_days_ago).count()
    
    # Для инженеров - только их дефекты
    if current_user.role == 'engineer':
        user_defects = Defect.query.filter(
            (Defect.assigned_to == current_user.id) | 
            (Defect.created_by == current_user.id)
        )
        total_defects = user_defects.count()
        
        for status in ['new', 'in_progress', 'on_review', 'closed', 'cancelled']:
            defects_by_status[status] = user_defects.filter_by(status=status).count()
        
        for priority in ['low', 'medium', 'high', 'critical']:
            defects_by_priority[priority] = user_defects.filter_by(priority=priority).count()
    
    return render_template('reports/dashboard.html',
                         total_defects=total_defects,
                         total_projects=total_projects,
                         defects_by_status=defects_by_status,
                         defects_by_priority=defects_by_priority,
                         recent_defects=recent_defects)

@reports_bp.route('/reports/export')
@login_required
def export_reports():
    # Параметры фильтрации
    project_id = request.args.get('project_id')
    status = request.args.get('status')
    priority = request.args.get('priority')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    format = request.args.get('format', 'excel')
    
    filters = {
        'project_id': project_id,
        'status': status,
        'priority': priority,
        'start_date': start_date,
        'end_date': end_date
    }
    
    return generate_defects_report_old(format, filters)

@reports_bp.route('/reports/defects-by-project')
@login_required
def defects_by_project():
    projects = Project.query.all()
    data = []
    
    for project in projects:
        defect_count = Defect.query.filter_by(project_id=project.id).count()
        if defect_count > 0:
            data.append({
                'project': project.name,
                'defects': defect_count
            })
    
    return jsonify(data)

@reports_bp.route('/reports/defects-timeline')
@login_required
def defects_timeline():
    # Дефекты за последние 30 дней по дням
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    defects = Defect.query.filter(Defect.created_at >= thirty_days_ago).all()
    
    timeline_data = {}
    for i in range(30):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        timeline_data[date] = 0
    
    for defect in defects:
        date_str = defect.created_at.strftime('%Y-%m-%d')
        if date_str in timeline_data:
            timeline_data[date_str] += 1
    
    # Преобразуем в массив для Chart.js
    result = [{'date': date, 'count': count} for date, count in timeline_data.items()]
    result.reverse()
    
    return jsonify(result)
