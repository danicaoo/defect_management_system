from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from models import db
from models.project import Project, ProjectStage
from models.defect import Defect
from datetime import datetime

projects_bp = Blueprint('projects', __name__)

@projects_bp.route('/projects')
@login_required
def list_projects():
    projects = Project.query.all()
    return render_template('projects/list.html', projects=projects)

@projects_bp.route('/projects/create', methods=['GET', 'POST'])
@login_required
def create_project():
    if current_user.role != 'manager':
        flash('Только менеджеры могут создавать проекты', 'danger')
        return redirect(url_for('projects.list_projects'))
    
    if request.method == 'POST':
        try:
            # Преобразуем строки дат в объекты date
            start_date_str = request.form.get('start_date')
            end_date_str = request.form.get('end_date')
            
            start_date = None
            end_date = None
            
            if start_date_str:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            if end_date_str:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            project = Project(
                name=request.form.get('name'),
                description=request.form.get('description'),
                address=request.form.get('address'),
                start_date=start_date,
                end_date=end_date,
                status=request.form.get('status', 'active')
            )
            db.session.add(project)
            db.session.commit()
            flash('Проект успешно создан!', 'success')
            return redirect(url_for('projects.list_projects'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при создании проекта: {str(e)}', 'danger')
    
    return render_template('projects/create.html')

@projects_bp.route('/projects/<int:project_id>')
@login_required
def project_detail(project_id):
    project = Project.query.get_or_404(project_id)
    defects = Defect.query.filter_by(project_id=project_id).all()
    return render_template('projects/detail.html', project=project, defects=defects)

@projects_bp.route('/projects/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    if current_user.role != 'manager':
        flash('Только менеджеры могут редактировать проекты', 'danger')
        return redirect(url_for('projects.list_projects'))
    
    project = Project.query.get_or_404(project_id)
    
    if request.method == 'POST':
        try:
            # Преобразуем строки дат в объекты date
            start_date_str = request.form.get('start_date')
            end_date_str = request.form.get('end_date')
            
            start_date = None
            end_date = None
            
            if start_date_str:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            if end_date_str:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            project.name = request.form.get('name')
            project.description = request.form.get('description')
            project.address = request.form.get('address')
            project.start_date = start_date
            project.end_date = end_date
            project.status = request.form.get('status', 'active')
            
            db.session.commit()
            flash('Проект успешно обновлен!', 'success')
            return redirect(url_for('projects.project_detail', project_id=project.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при обновлении проекта: {str(e)}', 'danger')
    
    return render_template('projects/edit.html', project=project)

@projects_bp.route('/projects/<int:project_id>/delete', methods=['POST'])
@login_required
def delete_project(project_id):
    if current_user.role != 'manager':
        return jsonify({'error': 'Только менеджеры могут удалять проекты'}), 403
    
    project = Project.query.get_or_404(project_id)
    
    try:
        # Проверяем, есть ли связанные дефекты
        if project.defects:
            return jsonify({'error': 'Нельзя удалить проект с привязанными дефектами'}), 400
        
        db.session.delete(project)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
