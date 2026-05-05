from datetime import datetime
from internet_shop import db, login_manager
from flask_login import UserMixin

# Определение ролей как констант
USER_ROLES = {
    'USER': 'user',
    'MANAGER': 'manager', 
    'ADMIN': 'admin'
}

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default=USER_ROLES['USER'])
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связи
    cart_items = db.relationship('CartItem', backref='user', lazy=True)
    
    # Методы для проверки ролей
    def is_admin(self):
        return self.role == USER_ROLES['ADMIN']
    
    def is_manager(self):
        return self.role == USER_ROLES['MANAGER']
    
    def is_manager_or_admin(self):
        return self.role in [USER_ROLES['MANAGER'], USER_ROLES['ADMIN']]
    
    def has_permission(self, permission):
        """Проверка наличия конкретного разрешения"""
        permissions = {
            'manage_products': self.is_manager_or_admin(),
            'manage_users': self.is_admin(),
            'view_admin_panel': self.is_manager_or_admin(),
            'delete_products': self.is_admin(),
        }
        return permissions.get(permission, False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(500))
    stock = db.Column(db.Integer, default=0)
    category = db.Column(db.String(50), default='Другое')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    # Связи
    cart_items = db.relationship('CartItem', backref='product', lazy=True)
    creator = db.relationship('User', backref='created_products', foreign_keys=[created_by])

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)