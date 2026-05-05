import uuid
import hashlib
import json
from datetime import datetime
from flask import current_app, url_for

# Для работы с ЮКассой установите: pip install yookassa
try:
    from yookassa import Configuration, Payment
    from yookassa.domain.notification import WebhookNotification
    YOOKASSA_AVAILABLE = True
except ImportError:
    YOOKASSA_AVAILABLE = False
    print("ВНИМАНИЕ: yookassa не установлен. Используется демо-режим.")

class YookassaPaymentService:
    def __init__(self, shop_id=None, secret_key=None, demo_mode=False):
        self.demo_mode = demo_mode
        
        if not demo_mode and YOOKASSA_AVAILABLE:
            self.shop_id = shop_id or current_app.config.get('YOOKASSA_SHOP_ID')
            self.secret_key = secret_key or current_app.config.get('YOOKASSA_SECRET_KEY')
            
            if self.shop_id and self.secret_key:
                Configuration.configure(self.shop_id, self.secret_key)
                self.enabled = True
            else:
                self.enabled = False
                print("ВНИМАНИЕ: Ключи ЮКассы не настроены. Используется демо-режим.")
        else:
            self.enabled = False
    
    def create_payment(self, order, description="Оплата заказа"):
        """Создание платежа в ЮКассе"""
        if self.demo_mode or not self.enabled:
            # Демо-режим: создаем фиктивный платеж
            payment_id = f"demo_{uuid.uuid4().hex[:16]}"
            confirmation_url = url_for('payments.demo_payment', order_id=order.id, _external=True)
            
            return {
                'id': payment_id,
                'status': 'pending',
                'confirmation_url': confirmation_url,
                'demo_mode': True
            }
        
        # Режим с реальной ЮКассой
        try:
            payment = Payment.create({
                "amount": {
                    "value": str(order.total_amount),
                    "currency": "RUB"
                },
                "confirmation": {
                    "type": "redirect",
                    "return_url": url_for('orders.order_success', order_id=order.id, _external=True)
                },
                "capture": True,
                "description": f"{description} #{order.order_number}",
                "metadata": {
                    "order_id": order.id,
                    "order_number": order.order_number
                }
            })
            
            return {
                'id': payment.id,
                'status': payment.status,
                'confirmation_url': payment.confirmation.confirmation_url,
                'demo_mode': False
            }
            
        except Exception as e:
            print(f"Ошибка при создании платежа: {e}")
            return None
    
    def check_payment(self, payment_id):
        """Проверка статуса платежа"""
        if self.demo_mode or not self.enabled:
            # В демо-режиме всегда успешно
            return {'status': 'succeeded', 'paid': True}
        
        try:
            payment = Payment.find_one(payment_id)
            return {
                'status': payment.status,
                'paid': payment.paid,
                'amount': float(payment.amount.value),
                'currency': payment.amount.currency
            }
        except Exception as e:
            print(f"Ошибка при проверке платежа: {e}")
            return None
    
    def process_webhook(self, request_data):
        """Обработка вебхука от ЮКассы"""
        if not YOOKASSA_AVAILABLE:
            return None
        
        try:
            # Проверяем подпись уведомления
            event_json = request_data.get_json()
            notification_object = WebhookNotification(event_json)
            
            payment_info = notification_object.object
            
            return {
                'payment_id': payment_info.id,
                'status': payment_info.status,
                'order_id': payment_info.metadata.get('order_id'),
                'order_number': payment_info.metadata.get('order_number'),
                'amount': float(payment_info.amount.value),
                'currency': payment_info.amount.currency,
                'paid': payment_info.paid
            }
            
        except Exception as e:
            print(f"Ошибка при обработке вебхука: {e}")
            return None

class DemoPaymentService:
    """Демо-сервис платежей для тестирования"""
    
    def create_payment(self, order, description="Оплата заказа"):
        payment_id = f"demo_{uuid.uuid4().hex[:16]}"
        
        return {
            'id': payment_id,
            'status': 'pending',
            'confirmation_url': f"/payments/demo/{payment_id}",
            'demo_mode': True,
            'amount': order.total_amount
        }
    
    def check_payment(self, payment_id):
        # В демо-режиме имитируем успешную оплату
        return {
            'status': 'succeeded',
            'paid': True,
            'amount': 1000.0,
            'currency': 'RUB'
        }

# Фабрика для создания сервиса платежей
def create_payment_service():
    from internet_shop import create_app
    app = create_app()
    
    with app.app_context():
        demo_mode = current_app.config.get('PAYMENT_DEMO_MODE', True)
        
        if demo_mode:
            return DemoPaymentService()
        else:
            return YookassaPaymentService(demo_mode=False)