from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from internet_shop.models.models import Product
from internet_shop.forms.forms import ProductForm
from internet_shop import db
from internet_shop.routes.admin import manager_or_admin_required

bp = Blueprint('manager', __name__, url_prefix='/manager')

@bp.route('/my-products')
@login_required
@manager_or_admin_required
def my_products():
    """Страница товаров менеджера"""
    products = Product.query.filter_by(created_by=current_user.id).order_by(
        Product.created_at.desc()).all()
    
    # Статистика для менеджера
    total_products = len(products)
    total_stock = sum(p.stock for p in products)
    total_value = sum(p.price * p.stock for p in products)
    low_stock = sum(1 for p in products if p.stock < 5)
    
    return render_template('manager/my_products.html',
                         products=products,
                         total_products=total_products,
                         total_stock=total_stock,
                         total_value=total_value,
                         low_stock=low_stock)

@bp.route('/quick-add', methods=['GET', 'POST'])
@login_required
@manager_or_admin_required
def quick_add():
    """Быстрое добавление товара для менеджеров"""
    form = ProductForm()
    
    if request.method == 'POST' and form.validate():
        product = Product(
            name=form.name.data,
            description=form.description.data or 'Описание отсутствует',
            price=form.price.data,
            stock=form.stock.data or 0,
            category=request.form.get('category', 'Другое'),
            created_by=current_user.id
        )
        
        # Простое добавление без изображения
        product.image = f"https://picsum.photos/400/300?random={product.id}"
        
        db.session.add(product)
        db.session.commit()
        
        flash(f'Товар "{product.name}" успешно добавлен!', 'success')
        return redirect(url_for('manager.my_products'))
    
    return render_template('manager/quick_add.html', form=form)