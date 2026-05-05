from flask import Blueprint, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from internet_shop.models.models import CartItem, Product
from internet_shop import db

bp = Blueprint('cart', __name__)

@bp.route('/')
@login_required
def view_cart():
    # Получаем товары в корзине текущего пользователя
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total_price = sum(item.product.price * item.quantity for item in cart_items if item.product)
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)

@bp.route('/add/<int:product_id>')
@login_required
def add_to_cart(product_id):
    # Проверяем, есть ли уже этот товар в корзине
    cart_item = CartItem.query.filter_by(
        user_id=current_user.id, 
        product_id=product_id
    ).first()
    
    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            product_id=product_id,
            quantity=1
        )
        db.session.add(cart_item)
    
    db.session.commit()
    flash('Товар добавлен в корзину', 'success')
    return redirect(url_for('products.product_list'))

@bp.route('/remove/<int:item_id>')
@login_required
def remove_from_cart(item_id):
    cart_item = CartItem.query.get_or_404(item_id)
    
    # Проверяем, принадлежит ли товар текущему пользователю
    if cart_item.user_id != current_user.id:
        flash('Ошибка доступа', 'danger')
        return redirect(url_for('cart.view_cart'))
    
    db.session.delete(cart_item)
    db.session.commit()
    flash('Товар удален из корзины', 'info')
    return redirect(url_for('cart.view_cart'))