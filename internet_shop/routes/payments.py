from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from internet_shop.models import Order, Payment, PaymentStatus, OrderStatus
from internet_shop.payments.yookassa_service import create_payment_service
from internet_shop import db
from datetime import datetime

bp = Blueprint('payments', __name__, url_prefix='/payments')

@bp.route('/webhook', methods=['POST'])
def webhook():
    """Вебхук для обработки уведомлений от ЮКассы"""
    payment_service = create_payment_service()
    
    if hasattr(payment_service, 'process_webhook'):
        payment_info = payment_service.process_webhook(request)
    else:
        # Для демо-сервиса
        data = request.get_json()
        payment_info = {
            'payment_id': data.get('payment_id') if data else f"demo_{request.args.get('payment_id')}",
            'status': 'succeeded',
            'order_id': request.args.get('order_id')
        }
    
    if payment_info:
        # Обновляем статус платежа и заказа
        payment = Payment.query.filter_by(payment_id=payment_info['payment_id']).first()
        
        if payment:
            payment.status = payment_info['status']
            payment.paid_at = datetime.utcnow() if payment_info.get('paid') else None
            
            # Обновляем статус заказа
            order = payment.order
            if payment_info['status'] == PaymentStatus.SUCCEEDED.value:
                order.status = OrderStatus.PAID.value
                order.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            return jsonify({'status': 'success'})
    
    return jsonify({'status': 'error'}), 400

@bp.route('/demo/<string:payment_id>')
@login_required
def demo_payment(payment_id):
    """Демо-страница оплаты для тестирования"""
    payment = Payment.query.filter_by(payment_id=payment_id).first_or_404()
    
    if payment.order.user_id != current_user.id and not current_user.is_manager_or_admin():
        flash('Доступ запрещен', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('payments/demo.html', payment=payment)

@bp.route('/demo/complete/<string:payment_id>', methods=['POST'])
@login_required
def demo_payment_complete(payment_id):
    """Завершение демо-платежа"""
    payment = Payment.query.filter_by(payment_id=payment_id).first_or_404()
    
    if payment.order.user_id != current_user.id and not current_user.is_manager_or_admin():
        return jsonify({'success': False, 'error': 'Доступ запрещен'}), 403
    
    # Обновляем статус платежа
    payment.status = PaymentStatus.SUCCEEDED.value
    payment.paid_at = datetime.utcnow()
    
    # Обновляем статус заказа
    order = payment.order
    order.status = OrderStatus.PAID.value
    order.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    flash('Оплата прошла успешно!', 'success')
    return jsonify({'success': True, 'redirect': url_for('orders.order_success', order_id=order.id)})

@bp.route('/status/<string:payment_id>')
@login_required
def payment_status(payment_id):
    """Проверка статуса платежа"""
    payment = Payment.query.filter_by(payment_id=payment_id).first_or_404()
    
    if payment.order.user_id != current_user.id and not current_user.is_manager_or_admin():
        return jsonify({'success': False, 'error': 'Доступ запрещен'}), 403
    
    payment_service = create_payment_service()
    status = payment_service.check_payment(payment_id)
    
    if status and status.get('paid'):
        # Обновляем статус в базе
        payment.status = PaymentStatus.SUCCEEDED.value
        payment.paid_at = datetime.utcnow()
        payment.order.status = OrderStatus.PAID.value
        db.session.commit()
    
    return jsonify({
        'success': True,
        'status': payment.status,
        'paid': payment.status == PaymentStatus.SUCCEEDED.value
    })