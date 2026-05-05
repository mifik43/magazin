from datetime import datetime
from enum import Enum
from internet_shop import db

class OrderStatus(Enum):
    PENDING = 'pending'          # Ожидает оплаты
    PAID = 'paid'                # Оплачен
    PROCESSING = 'processing'    # В обработке
    SHIPPED = 'shipped'          # Отправлен
    DELIVERED = 'delivered'      # Доставлен
    CANCELLED = 'cancelled'      # Отменен

class PaymentStatus(Enum):
    PENDING = 'pending'          # Ожидает оплаты
    SUCCEEDED = 'succeeded'      # Успешно оплачен
    CANCELED = 'canceled'        # Отменен
    REFUNDED = 'refunded'        # Возвращен

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    order_number = db.Column(db.String(20), unique=True, nullable=False)
    status = db.Column(db.String(20), default=OrderStatus.PENDING.value)
    total_amount = db.Column(db.Float, nullable=False)
    shipping_address = db.Column(db.Text)
    shipping_method = db.Column(db.String(50))
    shipping_cost = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    
    # Связи
    user = db.relationship('User', backref='orders', lazy=True)
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    payment = db.relationship('Payment', backref='order', lazy=True, uselist=False)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    product_price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    
    # Связи
    product = db.relationship('Product', backref='order_items', lazy=True)

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    payment_id = db.Column(db.String(100))  # ID платежа в ЮКассе
    payment_method = db.Column(db.String(50))  # card, apple_pay, google_pay и т.д.
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default=PaymentStatus.PENDING.value)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    paid_at = db.Column(db.DateTime)

class UserAddress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_default = db.Column(db.Boolean, default=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(50), nullable=False)
    postal_code = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связи
    user = db.relationship('User', backref='addresses', lazy=True)

# Добавим поле в модель User для бана/модерации
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user')
    is_active = db.Column(db.Boolean, default=True)  # Новое поле для бана
    balance = db.Column(db.Float, default=0)  # Баланс пользователя
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связи
    cart_items = db.relationship('CartItem', backref='user', lazy=True)
    created_products = db.relationship('Product', backref='creator', foreign_keys='Product.created_by', lazy=True)
    
    # Методы для проверки ролей
    def is_admin(self):
        return self.role == 'admin'
    
    def is_manager(self):
        return self.role == 'manager'
    
    def is_manager_or_admin(self):
        return self.role in ['manager', 'admin']
    
    def is_banned(self):
        return not self.is_active
    
    def has_permission(self, permission):
        permissions = {
            'manage_products': self.is_manager_or_admin(),
            'manage_users': self.is_admin(),
            'view_admin_panel': self.is_manager_or_admin(),
            'delete_products': self.is_admin(),
            'moderate_users': self.is_admin(),
            'view_orders': self.is_manager_or_admin(),
        }
        return permissions.get(permission, False)