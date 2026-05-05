from flask import Blueprint, render_template
from internet_shop.models.models import Product
from internet_shop import db

bp = Blueprint('products', __name__)

@bp.route('/')
def product_list():
    # Получаем все уникальные категории для фильтров
    categories = db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    
    # Получаем все товары (без пагинации для простоты)
    products = Product.query.all()
    
    return render_template('products.html', 
                         products=products, 
                         categories=categories,
                         total_products=len(products))


@bp.route('/<int:product_id>')
def product_detail(product_id):
    # Получаем конкретный товар по ID
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)