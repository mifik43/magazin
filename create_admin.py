#!/usr/bin/env python3
"""
Скрипт для создания/обновления администратора
Запуск: python create_admin.py
"""

import sys
import os
import hashlib

# Добавляем корневую директорию в путь Python
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def hash_password(password):
    """Функция хеширования пароля"""
    return hashlib.sha256(password.encode()).hexdigest()

def main():
    try:
        from internet_shop import create_app, db
        from internet_shop.models.models import User
        print("✓ Модули успешно импортированы")
    except ImportError as e:
        print(f"✗ Ошибка импорта: {e}")
        print("Убедитесь, что вы находитесь в корневой директории проекта")
        print("Структура должна быть:")
        print("- your_project/")
        print("  - internet_shop/")
        print("  - app.py")
        print("  - create_admin.py")
        print("  - config.py")
        return
    
    app = create_app()
    
    with app.app_context():
        # Проверяем, существует ли уже администратор
        admin = User.query.filter_by(email='admin@example.com').first()
        
        if admin:
            print("Администратор уже существует!")
            admin.is_admin = True
            admin.password_hash = hash_password('admin123')
            db.session.commit()
            print("✓ Права администратора обновлены и пароль сброшен!")
            print(f"  Email: {admin.email}")
            print(f"  Пароль: admin123")
        else:
            # Создаем нового администратора
            admin_user = User(
                username='admin',
                email='admin@example.com',
                password_hash=hash_password('admin123'),
                is_admin=True
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✓ Администратор создан успешно!")
            print("  Email: admin@example.com")
            print("  Пароль: admin123")
        
        # Показываем всех администраторов
        admins = User.query.filter_by(is_admin=True).all()
        print(f"\nВсего администраторов: {len(admins)}")
        for admin in admins:
            print(f"- {admin.username} ({admin.email})")
        
        print("\nДля входа используйте:")
        print("1. Откройте http://localhost:5000")
        print("2. Нажмите 'Войти'")
        print("3. Введите email: admin@example.com")
        print("4. Введите пароль: admin123")

if __name__ == '__main__':
    print("=== Создание администратора для интернет-магазина ===")
    main()