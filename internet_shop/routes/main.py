from flask import Blueprint, render_template
from internet_shop.models.models import Product

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    # Получаем 8 случайных товаров для главной страницы
    products = Product.query.order_by(Product.id.desc()).limit(8).all()
    return render_template('index.html', products=products)