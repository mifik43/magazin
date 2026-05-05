from .main import bp as main_bp
from .products import bp as products_bp
from .auth import bp as auth_bp
from .cart import bp as cart_bp

__all__ = ['main_bp', 'products_bp', 'auth_bp', 'cart_bp']