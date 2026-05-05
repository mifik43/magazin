import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from internet_shop import create_app, db
from internet_shop.models.models import Product

app = create_app()

sample_products = [
    {
        'name': 'Ноутбук Apple MacBook Air M2',
        'description': 'Ультратонкий и легкий ноутбук с процессором Apple M2, 13-дюймовым дисплеем Retina и временем работы до 18 часов.',
        'price': 129999,
        'stock': 7,
        'category': 'Компьютеры',
        'image': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80'
    },
    {
        'name': 'Смартфон iPhone 15 Pro',
        'description': 'Флагманский смартфон с титановым корпусом, камерой 48 Мп и процессором A17 Pro.',
        'price': 149999,
        'stock': 12,
        'category': 'Смартфоны',
        'image': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80'
    },
    {
        'name': 'Наушники Sony WH-1000XM5',
        'description': 'Беспроводные наушники с улучшенным шумоподавлением и временем работы до 30 часов.',
        'price': 34999,
        'stock': 15,
        'category': 'Электроника',
        'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80'
    },
    # Добавьте больше товаров с категориями...
]

with app.app_context():
    # Удаляем старые товары
    Product.query.delete()
    db.session.commit()
    
    # Добавляем новые товары
    for product_data in sample_products:
        product = Product(**product_data)
        db.session.add(product)
    
    db.session.commit()
    print(f"Добавлено {len(sample_products)} товаров с категориями")