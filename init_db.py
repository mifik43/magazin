import sys
import os
import hashlib
from datetime import datetime
from internet_shop import create_app, db
from internet_shop.models.models import User, Product, CartItem, USER_ROLES

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))



app = create_app()

def hash_password(password):
    """Функция хеширования пароля"""
    return hashlib.sha256(password.encode()).hexdigest()

def setup_test_data():
    """Настройка тестовых данных"""
    print("\n📊 Настройка тестовых данных...")
    
    # Создаем администратора
    admin_user = User(
        username='admin',
        email='admin@example.com',
        password_hash=hash_password('admin123'),
        role=USER_ROLES['ADMIN'],
        created_at=datetime.utcnow()
    )
    db.session.add(admin_user)
    
    # Создаем менеджера
    manager_user = User(
        username='manager',
        email='manager@example.com',
        password_hash=hash_password('manager123'),
        role=USER_ROLES['MANAGER'],
        created_at=datetime.utcnow()
    )
    db.session.add(manager_user)
    
    # Создаем обычного пользователя
    test_user = User(
        username='testuser',
        email='test@example.com',
        password_hash=hash_password('test123'),
        role=USER_ROLES['USER'],
        created_at=datetime.utcnow()
    )
    db.session.add(test_user)
    
    # Тестовые товары
    sample_products = [
        {
            'name': 'Ноутбук Apple MacBook Air M2',
            'description': 'Ультратонкий и легкий ноутбук с процессором Apple M2, 13-дюймовым дисплеем Retina и временем работы до 18 часов.',
            'price': 129999.99,
            'stock': 7,
            'category': 'Компьютеры',
            'image': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80',
            'created_by': 1
        },
        {
            'name': 'Смартфон iPhone 15 Pro',
            'description': 'Флагманский смартфон с титановым корпусом, камерой 48 Мп и процессором A17 Pro.',
            'price': 149999.99,
            'stock': 12,
            'category': 'Смартфоны',
            'image': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80',
            'created_by': 2
        },
        {
            'name': 'Наушники Sony WH-1000XM5',
            'description': 'Беспроводные наушники с улучшенным шумоподавлением и временем работы до 30 часов.',
            'price': 34999.99,
            'stock': 15,
            'category': 'Электроника',
            'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80',
            'created_by': 1
        },
        {
            'name': 'Игровая консоль PlayStation 5',
            'description': 'Новое поколение игровых консолей с поддержкой 4K и 120 Гц, SSD на 825 ГБ.',
            'price': 69999.99,
            'stock': 3,
            'category': 'Электроника',
            'image': 'https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80',
            'created_by': 2
        },
        {
            'name': 'Фотокамера Canon EOS R6',
            'description': 'Беззеркальная камера с матрицей 20 Мп, стабилизацией и скоростью съемки 20 кадров/с.',
            'price': 249999.99,
            'stock': 5,
            'category': 'Электроника',
            'image': 'https://images.unsplash.com/photo-1502920917128-1aa500764cbd?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80',
            'created_by': 1
        },
        {
            'name': 'Умные часы Apple Watch Series 9',
            'description': 'Смарт-часы с датчиком кислорода в крови, всегда включенным дисплеем и защитой от воды.',
            'price': 45999.99,
            'stock': 20,
            'category': 'Аксессуары',
            'image': 'https://images.unsplash.com/photo-1546868871-7041f2a55e12?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80',
            'created_by': 2
        }
    ]
    
    for product_data in sample_products:
        product = Product(**product_data)
        db.session.add(product)
    
    # Тестовые товары в корзине
    cart_item1 = CartItem(
        user_id=3,  # testuser
        product_id=1,
        quantity=2
    )
    db.session.add(cart_item1)
    
    cart_item2 = CartItem(
        user_id=3,
        product_id=2,
        quantity=1
    )
    db.session.add(cart_item2)
    
    return len(sample_products)

with app.app_context():
    print("=" * 50)
    print("🛠️  Инициализация базы данных TechShop...")
    print("=" * 50)
    
    # Создаем таблицы
    try:
        db.create_all()
        print("✅ Таблицы созданы успешно!")
    except Exception as e:
        print(f"❌ Ошибка при создании таблиц: {e}")
        sys.exit(1)
    
    # Проверяем, есть ли уже данные
    if User.query.first():
        print("\n📁 База данных уже содержит данные")
        
        # Обновляем пользователей если нужно
        users_to_update = [
            ('admin@example.com', USER_ROLES['ADMIN'], 'admin123'),
            ('manager@example.com', USER_ROLES['MANAGER'], 'manager123'),
            ('test@example.com', USER_ROLES['USER'], 'test123')
        ]
        
        updated_count = 0
        for email, role, password in users_to_update:
            user = User.query.filter_by(email=email).first()
            if user:
                user.role = role
                user.password_hash = hash_password(password)
                updated_count += 1
        
        db.session.commit()
        print(f"✅ Обновлено {updated_count} пользователей")
        
    else:
        print("\n📊 Создание тестовых данных...")
        product_count = setup_test_data()
        db.session.commit()
        print(f"✅ Добавлено {product_count} тестовых товаров")
    
    # Выводим итоговую информацию
    print("\n" + "=" * 50)
    print("🎉 База данных готова к работе!")
    print("=" * 50)
    print("\n👥 Статистика базы данных:")
    print(f"  • Пользователей: {User.query.count()}")
    print(f"  • Товаров: {Product.query.count()}")
    print(f"  • Записей в корзине: {CartItem.query.count()}")
    
    print("\n🔑 Тестовые учетные записи:")
    users = User.query.all()
    for user in users:
        role_icon = "👑" if user.role == USER_ROLES['ADMIN'] else "👔" if user.role == USER_ROLES['MANAGER'] else "👤"
        print(f"  • {role_icon} {user.username}: {user.email} / password: {user.password_hash[:10]}...")
    
    print("\n🔧 Права пользователей:")
    print("  • 👑 Администратор: полный доступ ко всему")
    print("  • 👔 Менеджер: добавление и редактирование товаров")
    print("  • 👤 Пользователь: покупки, корзина, заказы")
    
    print("\n🚀 Запустите приложение командой: python app.py")
    print("=" * 50)