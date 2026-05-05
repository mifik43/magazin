from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from internet_shop.models import Order, OrderItem, OrderStatus, UserAddress, CartItem, Product
from internet_shop.payments.yookassa_service import create_payment_service
from internet_shop import db
import uuid
from datetime import datetime

bp = Blueprint('orders', __name__, url_prefix='/orders')

@bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Оформление заказа"""
    # Получаем товары из корзины
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    
    if not cart_items:
        flash('Ваша корзина пуста', 'warning')
        return redirect(url_for('cart.view_cart'))
    
    # Проверяем наличие товаров
    for item in cart_items:
        if item.product.stock < item.quantity:
            flash(f'Товар "{item.product.name}" недоступен в нужном количестве', 'danger')
            return redirect(url_for('cart.view_cart'))
    
    # Подсчет итоговой суммы
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    shipping_cost = 0 if subtotal >= 10000 else 500  # Бесплатная доставка от 10000
    total = subtotal + shipping_cost
    
    # Получаем адреса пользователя
    addresses = UserAddress.query.filter_by(user_id=current_user.id).all()
    
    if request.method == 'POST':
        # Обработка оформления заказа
        address_id = request.form.get('address_id')
        shipping_method = request.form.get('shipping_method', 'standard')
        notes = request.form.get('notes', '')
        
        # Получаем или создаем адрес
        if address_id:
            address = UserAddress.query.get(address_id)
        else:
            # Создаем новый адрес
            address = UserAddress(
                user_id=current_user.id,
                full_name=request.form.get('full_name'),
                phone=request.form.get('phone'),
                address=request.form.get('address'),
                city=request.form.get('city'),
                postal_code=request.form.get('postal_code'),
                is_default=not addresses  # Если это первый адрес
            )
            db.session.add(address)
            db.session.flush()
        
        # Создаем заказ
        order = Order(
            user_id=current_user.id,
            order_number=generate_order_number(),
            status=OrderStatus.PENDING.value,
            total_amount=total,
            shipping_address=f"{address.full_name}, {address.phone}, {address.city}, {address.address}",
            shipping_method=shipping_method,
            shipping_cost=shipping_cost
        )
        db.session.add(order)
        db.session.flush()  # Получаем ID заказа
        
        # Создаем элементы заказа
        for cart_item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product.id,
                product_name=cart_item.product.name,
                product_price=cart_item.product.price,
                quantity=cart_item.quantity,
                total_price=cart_item.product.price * cart_item.quantity
            )
            db.session.add(order_item)
            
            # Уменьшаем количество товара на складе
            cart_item.product.stock -= cart_item.quantity
        
        # Очищаем корзину
        CartItem.query.filter_by(user_id=current_user.id).delete()
        
        db.session.commit()
        
        flash('Заказ успешно создан! Теперь можно перейти к оплате.', 'success')
        return redirect(url_for('orders.payment', order_id=order.id))
    
    return render_template('orders/checkout.html',
                         cart_items=cart_items,
                         subtotal=subtotal,
                         shipping_cost=shipping_cost,
                         total=total,
                         addresses=addresses)

@bp.route('/payment/<int:order_id>', methods=['GET', 'POST'])
@login_required
def payment(order_id):
    """Оплата заказа"""
    order = Order.query.get_or_404(order_id)
    
    # Проверяем, что заказ принадлежит пользователю
    if order.user_id != current_user.id:
        flash('Доступ запрещен', 'danger')
        return redirect(url_for('main.index'))
    
    # Проверяем статус заказа
    if order.status != OrderStatus.PENDING.value:
        flash('Этот заказ уже обработан', 'info')
        return redirect(url_for('orders.order_detail', order_id=order.id))
    
    payment_service = create_payment_service()
    
    if request.method == 'POST':
        payment_method = request.form.get('payment_method', 'card')
        
        # Создаем платеж
        payment_data = payment_service.create_payment(
            order, 
            description=f"Оплата заказа #{order.order_number}"
        )
        
        if payment_data:
            # Сохраняем информацию о платеже
            from internet_shop.models import Payment, PaymentStatus
            payment = Payment(
                order_id=order.id,
                payment_id=payment_data['id'],
                payment_method=payment_method,
                amount=order.total_amount,
                status=PaymentStatus.PENDING.value,
                description=f"Оплата заказа #{order.order_number}"
            )
            db.session.add(payment)
            db.session.commit()
            
            # Перенаправляем на страницу оплаты
            if payment_data.get('confirmation_url'):
                return redirect(payment_data['confirmation_url'])
    
    return render_template('orders/payment.html', order=order)

@bp.route('/success/<int:order_id>')
@login_required
def order_success(order_id):
    """Страница успешной оплаты"""
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id:
        flash('Доступ запрещен', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('orders/success.html', order=order)

@bp.route('/detail/<int:order_id>')
@login_required
def order_detail(order_id):
    """Детали заказа"""
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id and not current_user.is_manager_or_admin():
        flash('Доступ запрещен', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('orders/detail.html', order=order)

@bp.route('/list')
@login_required
def order_list():
    """Список заказов пользователя"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    if current_user.is_manager_or_admin():
        # Админы и менеджеры видят все заказы
        orders = Order.query.order_by(Order.created_at.desc()).paginate(page=page, per_page=per_page)
    else:
        # Пользователи видят только свои заказы
        orders = Order.query.filter_by(user_id=current_user.id).order_by(
            Order.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return render_template('orders/list.html', orders=orders)

@bp.route('/cancel/<int:order_id>', methods=['POST'])
@login_required
def cancel_order(order_id):
    """Отмена заказа"""
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id and not current_user.is_admin():
        flash('Доступ запрещен', 'danger')
        return redirect(url_for('orders.order_list'))
    
    # Можно отменять только заказы со статусом pending или processing
    if order.status not in [OrderStatus.PENDING.value, OrderStatus.PROCESSING.value]:
        flash('Невозможно отменить заказ с текущим статусом', 'danger')
        return redirect(url_for('orders.order_detail', order_id=order.id))
    
    # Возвращаем товары на склад
    for item in order.items:
        product = Product.query.get(item.product_id)
        if product:
            product.stock += item.quantity
    
    # Обновляем статус заказа
    order.status = OrderStatus.CANCELLED.value
    order.updated_at = datetime.utcnow()
    
    # Обновляем статус платежа, если есть
    if order.payment:
        order.payment.status = 'canceled'
    
    db.session.commit()
    
    flash('Заказ успешно отменен', 'success')
    return redirect(url_for('orders.order_detail', order_id=order.id))

def generate_order_number():
    """Генерация уникального номера заказа"""
    date_str = datetime.utcnow().strftime('%Y%m%d')
    random_str = str(uuid.uuid4().int)[:8]
    return f"ORD-{date_str}-{random_str}"