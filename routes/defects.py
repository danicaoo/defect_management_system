
from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from models import db
from models.defect import Defect, DefectHistory, DefectAttachment
from models.project import Project
from models.user import User
from models.comment import Comment
from config import Config
from datetime import datetime

defects_bp = Blueprint('defects', __name__)

@defects_bp.route('/defects')
@login_required
def list_defects():
    # Фильтрация
    status_filter = request.args.get('status')
    priority_filter = request.args.get('priority')
    project_filter = request.args.get('project_id')
    
    query = Defect.query
    
    if status_filter:
        query = query.filter(Defect.status == status_filter)
    if priority_filter:
        query = query.filter(Defect.priority == priority_filter)
    if project_filter:
        query = query.filter(Defect.project_id == project_filter)
    
    # Для инженеров показываем только их дефекты
    if current_user.role == 'engineer':
        query = query.filter(
            (Defect.assigned_to == current_user.id) | 
            (Defect.created_by == current_user.id)
        )
    
    defects = query.order_by(Defect.created_at.desc()).all()
    projects = Project.query.all()
    
    return render_template('defects/list.html', 
                         defects=defects, 
                         projects=projects,
                         filters={
                             'status': status_filter,
                             'priority': priority_filter,
                             'project_id': project_filter
                         })

@defects_bp.route('/defects/create', methods=['GET', 'POST'])
@login_required
def create_defect():
    if request.method == 'POST':
        try:
            # Преобразуем строку даты в объект date
            due_date_str = request.form.get('due_date')
            due_date = None
            
            if due_date_str:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            
            defect = Defect(
                title=request.form.get('title'),
                description=request.form.get('description'),
                priority=request.form.get('priority', 'medium'),
                project_id=request.form.get('project_id'),
                assigned_to=request.form.get('assigned_to') or None,
                due_date=due_date,
                created_by=current_user.id
            )
            
            db.session.add(defect)
            db.session.commit()
            
            # Запись в историю
            history = DefectHistory(
                defect_id=defect.id,
                user_id=current_user.id,
                field_name='created',
                new_value='Дефект создан'
            )
            db.session.add(history)
            db.session.commit()
            
            flash('Дефект успешно создан!', 'success')
            return redirect(url_for('defects.list_defects'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при создании дефекта: {str(e)}', 'danger')
    
    projects = Project.query.all()
    engineers = User.query.filter_by(role='engineer').all()
    return render_template('defects/create.html', 
                         projects=projects, 
                         engineers=engineers)

@defects_bp.route('/defects/<int:defect_id>')
@login_required
def defect_detail(defect_id):
    defect = Defect.query.get_or_404(defect_id)
    
    # Проверка прав доступа
    if (current_user.role == 'engineer' and 
        defect.created_by != current_user.id and 
        defect.assigned_to != current_user.id):
        flash('У вас нет доступа к этому дефекту', 'danger')
        return redirect(url_for('defects.list_defects'))
    
    return render_template('defects/detail.html', defect=defect)

@defects_bp.route('/defects/<int:defect_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_defect(defect_id):
    defect = Defect.query.get_or_404(defect_id)
    
    # Проверка прав доступа
    if not current_user.can_edit_defect(defect):
        flash('У вас нет прав для редактирования этого дефекта', 'danger')
        return redirect(url_for('defects.defect_detail', defect_id=defect_id))
    
    if request.method == 'POST':
        try:
            # Преобразуем строку даты в объект date
            due_date_str = request.form.get('due_date')
            due_date = None
            
            if due_date_str:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            
            # Сохраняем старые значения для истории
            old_assignee = defect.assigned_to
            old_priority = defect.priority
            old_due_date = defect.due_date
            
            defect.title = request.form.get('title')
            defect.description = request.form.get('description')
            defect.priority = request.form.get('priority')
            defect.assigned_to = request.form.get('assigned_to') or None
            defect.due_date = due_date
            
            # Запись в историю изменений
            if old_assignee != defect.assigned_to:
                history = DefectHistory(
                    defect_id=defect.id,
                    user_id=current_user.id,
                    field_name='assigned_to',
                    old_value=str(old_assignee) if old_assignee else '',
                    new_value=str(defect.assigned_to) if defect.assigned_to else ''
                )
                db.session.add(history)
            
            if old_priority != defect.priority:
                history = DefectHistory(
                    defect_id=defect.id,
                    user_id=current_user.id,
                    field_name='priority',
                    old_value=old_priority,
                    new_value=defect.priority
                )
                db.session.add(history)
            
            db.session.commit()
            flash('Дефект успешно обновлен!', 'success')
            return redirect(url_for('defects.defect_detail', defect_id=defect.id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при обновлении дефекта: {str(e)}', 'danger')
    
    projects = Project.query.all()
    engineers = User.query.filter_by(role='engineer').all()
    return render_template('defects/edit.html', 
                         defect=defect, 
                         projects=projects, 
                         engineers=engineers)

@defects_bp.route('/defects/<int:defect_id>/update-status', methods=['POST'])
@login_required
def update_defect_status(defect_id):
    defect = Defect.query.get_or_404(defect_id)
    
    if not current_user.can_edit_defect(defect):
        return jsonify({'error': 'Нет прав для изменения статуса'}), 403
    
    new_status = request.json.get('status')
    comment_text = request.json.get('comment', '')
    
    if new_status not in Config.DEFECT_STATUSES:
        return jsonify({'error': 'Неверный статус'}), 400
    
    try:
        old_status = defect.status
        defect.status = new_status
        
        # Запись в историю
        history = DefectHistory(
            defect_id=defect.id,
            user_id=current_user.id,
            field_name='status',
            old_value=old_status,
            new_value=new_status
        )
        db.session.add(history)
        
        # Добавление комментария если есть
        if comment_text:
            comment = Comment(
                defect_id=defect.id,
                user_id=current_user.id,
                text=comment_text
            )
            db.session.add(comment)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'new_status': new_status,
            'status_text': Config.DEFECT_STATUSES[new_status]
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@defects_bp.route('/defects/<int:defect_id>/add-comment', methods=['POST'])
@login_required
def add_comment(defect_id):
    defect = Defect.query.get_or_404(defect_id)
    
    if (current_user.role == 'engineer' and 
        defect.created_by != current_user.id and 
        defect.assigned_to != current_user.id):
        return jsonify({'error': 'Нет прав для добавления комментария'}), 403
    
    comment_text = request.json.get('comment')
    
    if not comment_text:
        return jsonify({'error': 'Комментарий не может быть пустым'}), 400
    
    try:
        comment = Comment(
            defect_id=defect.id,
            user_id=current_user.id,
            text=comment_text
        )
        db.session.add(comment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'comment': {
                'text': comment_text,
                'author': current_user.get_full_name(),
                'created_at': comment.created_at.strftime('%d.%m.%Y %H:%M')
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
