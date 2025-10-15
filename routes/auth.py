
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.verify_password(password):
            login_user(user)
            flash('Вы успешно вошли в систему!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Неверный email или пароль', 'danger')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('auth.login'))

# Простая страница входа
@auth_bp.route('/simple-login')
def simple_login():
    # Автоматический вход для демонстрации
    user = User.query.filter_by(email='admin@systemcontrol.ru').first()
    if user:
        login_user(user)
        flash('Демо-вход выполнен успешно!', 'success')
        return redirect(url_for('dashboard'))
    else:
        flash('Демо-пользователь не найден', 'danger')
        return redirect(url_for('auth.login'))
