from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from internet_shop.models.models import Product, User, CartItem, USER_ROLES
from internet_shop.passwords import hash_password
from runtime_security import strong_password
from internet_shop.forms.forms import ProductForm
from internet_shop import db
from werkzeug.utils import secure_filename
import os
from datetime import datetime

bp = Blueprint('admin', __name__, url_prefix='/admin')

# Декораторы для проверки прав
def permission_required(permission):
    def decorator(f):
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.has_permission(permission):
                abort(403)
            return f(*args, **kwargs)
        decorated_function.__name__ = f.__name__
        return decorated_function
    return decorator

def admin_required(f):
    return permission_required('manage_users')(f)

def manager_or_admin_required(f):
    return permission_required('manage_products')(f)

def admin_panel_required(f):
    return permission_required('view_admin_panel')(f)

@bp.route('/')
@login_required
@admin_panel_required
def admin_dashboard():
    """Панель управления для админа и менеджера"""
    # Статистика для админ-панели
    total_products = Product.query.count()
    total_users = User.query.count()
    low_stock_products = Product.query.filter(Product.stock < 10).count()
    
    # Разные данные для админов и менеджеров
    if current_user.is_admin():
        recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
        recent_products = Product.query.order_by(Product.created_at.desc()).limit(6).all()
    else:
        # Менеджеры видят только созданные ими товары
        recent_users = []
        recent_products = Product.query.filter_by(created_by=current_user.id).order_by(
            Product.created_at.desc()).limit(6).all()
    
    return render_template('admin/dashboard.html', 
                         total_products=total_products,
                         total_users=total_users,
                         low_stock_products=low_stock_products,
                         recent_users=recent_users,
                         recent_products=recent_products,
                         current_user=current_user,
                         now=datetime.now())

@bp.route('/products')
@login_required
@manager_or_admin_required
def manage_products():
    """Управление товарами"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    if current_user.is_admin():
        # Админы видят все товары
        products = Product.query.order_by(Product.created_at.desc()).paginate(page=page, per_page=per_page)
    else:
        # Менеджеры видят только свои товары
        products = Product.query.filter_by(created_by=current_user.id).order_by(
            Product.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return render_template('admin/products.html', products=products, current_user=current_user)

@bp.route('/products/add', methods=['GET', 'POST'])
@login_required
@manager_or_admin_required
def add_product():
    """Добавление нового товара"""
    form = ProductForm()
    
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            stock=form.stock.data,
            category=request.form.get('category', 'Другое'),
            created_by=current_user.id
        )
        
        # Обработка загрузки изображения
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                filename = secure_filename(file.filename)
                product.image = f"https://picsum.photos/400/300?random={product.id}"
        
        db.session.add(product)
        db.session.commit()
        
        flash('Товар успешно добавлен!', 'success')
        return redirect(url_for('admin.manage_products'))
    
    return render_template('admin/add_product.html', form=form)

@bp.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
@manager_or_admin_required
def edit_product(product_id):
    """Редактирование товара"""
    product = Product.query.get_or_404(product_id)
    
    # Проверка прав на редактирование
    if not current_user.is_admin() and product.created_by != current_user.id:
        flash('Вы можете редактировать только свои товары!', 'danger')
        return redirect(url_for('admin.manage_products'))
    
    form = ProductForm()
    
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.stock = form.stock.data
        product.category = request.form.get('category', product.category)
        
        # Обработка загрузки нового изображения
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                filename = secure_filename(file.filename)
                product.image = f"https://picsum.photos/400/300?random={product.id}"
        
        db.session.commit()
        flash('Товар успешно обновлен!', 'success')
        return redirect(url_for('admin.manage_products'))
    
    # Заполняем форму текущими данными
    elif request.method == 'GET':
        form.name.data = product.name
        form.description.data = product.description
        form.price.data = product.price
        form.stock.data = product.stock
    
    return render_template('admin/edit_product.html', form=form, product=product)

@bp.route('/products/delete/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    """Удаление товара (только для админов)"""
    product = Product.query.get_or_404(product_id)
    
    # Удаляем все записи в корзине, связанные с этим товаром
    CartItem.query.filter_by(product_id=product_id).delete()
    
    db.session.delete(product)
    db.session.commit()
    
    flash('Товар успешно удален!', 'success')
    return redirect(url_for('admin.manage_products'))

@bp.route('/users')
@login_required
@admin_required
def manage_users():
    """Управление пользователями"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    users = User.query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page)
    return render_template('admin/users.html', users=users, USER_ROLES=USER_ROLES)

@bp.route('/users/change_role/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def change_user_role(user_id):
    """Изменение роли пользователя"""
    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role')
    
    # Проверяем валидность роли
    valid_roles = list(USER_ROLES.values())
    if new_role not in valid_roles:
        flash('Некорректная роль!', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Не позволяем менять роль самому себе (админу)
    if user.id == current_user.id:
        flash('Вы не можете изменить свою собственную роль!', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    user.role = new_role
    db.session.commit()
    
    role_names = {
        USER_ROLES['USER']: 'пользователя',
        USER_ROLES['MANAGER']: 'менеджера',
        USER_ROLES['ADMIN']: 'администратора'
    }
    
    flash(f'Роль пользователя {user.username} изменена на "{role_names[new_role]}"', 'success')
    return redirect(url_for('admin.manage_users'))

@bp.route('/users/create', methods=['POST'])
@login_required
@admin_required
def create_user():
    """Создание нового пользователя (только для админов)"""
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role', USER_ROLES['USER'])
    
    if not all([username, email, password]):
        flash('Все поля обязательны для заполнения!', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Проверяем, существует ли пользователь
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        flash('Пользователь с таким email уже существует!', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Хешируем пароль
    if role not in USER_ROLES.values():
        abort(400)
    try:
        strong_password(password, username)
    except ValueError as exc:
        flash(str(exc), 'danger')
        return redirect(url_for('admin.manage_users'))
    password_hash = hash_password(password)
    
    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        role=role
    )
    
    db.session.add(user)
    db.session.commit()
    
    flash(f'Пользователь {username} успешно создан!', 'success')
    return redirect(url_for('admin.manage_users'))

@bp.before_request
def check_admin_access():
    """Проверка доступа к админским маршрутам"""
    if request.endpoint and request.endpoint.startswith('admin.'):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if not current_user.is_manager_or_admin():
            abort(403)

@bp.route('/users/ban/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def ban_user(user_id):
    """Бан пользователя"""
    user = User.query.get_or_404(user_id)
    
    # Нельзя забанить самого себя
    if user.id == current_user.id:
        flash('Вы не можете забанить себя!', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    user.is_active = False
    db.session.commit()
    
    flash(f'Пользователь {user.username} забанен', 'success')
    return redirect(url_for('admin.manage_users'))

@bp.route('/users/unban/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def unban_user(user_id):
    """Разбан пользователя"""
    user = User.query.get_or_404(user_id)
    
    user.is_active = True
    db.session.commit()
    
    flash(f'Пользователь {user.username} разбанен', 'success')
    return redirect(url_for('admin.manage_users'))

@bp.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Удаление пользователя"""
    user = User.query.get_or_404(user_id)
    
    # Нельзя удалить самого себя
    if user.id == current_user.id:
        flash('Вы не можете удалить себя!', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Удаляем все связанные данные
    CartItem.query.filter_by(user_id=user_id).delete()
    UserAddress.query.filter_by(user_id=user_id).delete()
    
    # Для заказов нужно более аккуратное удаление
    orders = Order.query.filter_by(user_id=user_id).all()
    for order in orders:
        OrderItem.query.filter_by(order_id=order.id).delete()
        if order.payment:
            db.session.delete(order.payment)
        db.session.delete(order)
    
    db.session.delete(user)
    db.session.commit()
    
    flash(f'Пользователь {user.username} удален', 'success')
    return redirect(url_for('admin.manage_users'))

@bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    """Редактирование пользователя"""
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        role = request.form.get('role')
        balance = request.form.get('balance', 0, type=float)
        
        # Проверяем уникальность email
        existing_user = User.query.filter(User.email == email, User.id != user.id).first()
        if existing_user:
            flash('Пользователь с таким email уже существует!', 'danger')
            return redirect(url_for('admin.edit_user', user_id=user_id))
        
        # Проверяем уникальность username
        existing_user = User.query.filter(User.username == username, User.id != user.id).first()
        if existing_user:
            flash('Пользователь с таким именем уже существует!', 'danger')
            return redirect(url_for('admin.edit_user', user_id=user_id))
        
        user.username = username
        user.email = email
        user.role = role
        user.balance = balance
        
        db.session.commit()
        flash('Данные пользователя обновлены', 'success')
        return redirect(url_for('admin.manage_users'))
    
    return render_template('admin/edit_user.html', user=user)

@bp.route('/orders')
@login_required
@manager_or_admin_required
def manage_orders():
    """Управление заказами"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Фильтрация
    status_filter = request.args.get('status')
    search = request.args.get('search')
    
    query = Order.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    if search:
        query = query.filter(
            (Order.order_number.ilike(f'%{search}%')) |
            (Order.shipping_address.ilike(f'%{search}%'))
        )
    
    orders = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return render_template('admin/orders.html', orders=orders)

@bp.route('/orders/update_status/<int:order_id>', methods=['POST'])
@login_required
@manager_or_admin_required
def update_order_status(order_id):
    """Обновление статуса заказа"""
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    # Проверяем валидность статуса
    valid_statuses = [status.value for status in OrderStatus]
    if new_status not in valid_statuses:
        flash('Некорректный статус', 'danger')
        return redirect(url_for('admin.manage_orders'))
    
    order.status = new_status
    order.updated_at = datetime.utcnow()
    
    # Если заказ доставлен, увеличиваем баланс создателя товаров
    if new_status == OrderStatus.DELIVERED.value:
        for item in order.items:
            if item.product.created_by:
                creator = User.query.get(item.product.created_by)
                if creator:
                    creator.balance += item.total_price * 0.8  # 80% от стоимости товара
    
    db.session.commit()
    
    flash(f'Статус заказа #{order.order_number} обновлен', 'success')
    return redirect(url_for('admin.manage_orders'))

@bp.route('/statistics')
@login_required
@admin_required
def statistics():
    """Расширенная статистика"""
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    
    # Общая статистика
    total_users = User.query.count()
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_revenue = db.session.query(func.sum(Order.total_amount)).scalar() or 0
    
    # Статистика за последние 30 дней
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    recent_orders = Order.query.filter(Order.created_at >= thirty_days_ago).count()
    recent_revenue = db.session.query(func.sum(Order.total_amount)).filter(
        Order.created_at >= thirty_days_ago
    ).scalar() or 0
    
    # Статистика по статусам заказов
    orders_by_status = db.session.query(
        Order.status,
        func.count(Order.id).label('count')
    ).group_by(Order.status).all()
    
    # Топ товаров
    top_products = db.session.query(
        Product.name,
        func.sum(OrderItem.quantity).label('total_sold'),
        func.sum(OrderItem.total_price).label('total_revenue')
    ).join(OrderItem, OrderItem.product_id == Product.id
    ).group_by(Product.id
    ).order_by(func.sum(OrderItem.quantity).desc()
    ).limit(10).all()
    
    # Топ пользователей
    top_users = db.session.query(
        User.username,
        func.count(Order.id).label('order_count'),
        func.sum(Order.total_amount).label('total_spent')
    ).join(Order, Order.user_id == User.id
    ).group_by(User.id
    ).order_by(func.sum(Order.total_amount).desc()
    ).limit(10).all()
    
    return render_template('admin/statistics.html',
                         total_users=total_users,
                         total_products=total_products,
                         total_orders=total_orders,
                         total_revenue=total_revenue,
                         recent_orders=recent_orders,
                         recent_revenue=recent_revenue,
                         orders_by_status=orders_by_status,
                         top_products=top_products,
                         top_users=top_users)