from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from internet_shop.forms.forms import LoginForm, RegistrationForm
from internet_shop.models.models import User
from internet_shop import db
from internet_shop.passwords import hash_password, verify_password

bp = Blueprint('auth', __name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        # Проверяем хеш пароля
        ok, upgrade = verify_password(user.password_hash if user else None, form.password.data)
        if user and ok:
            if upgrade and user.role in ('admin', 'manager'):
                flash('Для старой учётной записи сотрудника требуется безопасный локальный сброс пароля.', 'danger')
                return redirect(url_for('auth.login'))
            if upgrade:
                user.password_hash = hash_password(form.password.data)
                db.session.commit()
            login_user(user)
            flash('Вы успешно вошли в систему!', 'success')
            return redirect(url_for('main.index'))
        else:
            flash('Неверный email или пароль', 'danger')
    return render_template('login.html', form=form)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Хешируем пароль перед сохранением
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=hash_password(form.password.data)
        )
        db.session.add(user)
        db.session.commit()
        flash('Регистрация прошла успешно! Теперь вы можете войти.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html', form=form)

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы успешно вышли из системы.', 'info')
    return redirect(url_for('main.index'))