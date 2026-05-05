import sys
import os
import hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from internet_shop import create_app, db
from internet_shop.models.models import User

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_admin():
    app = create_app()
    
    with app.app_context():
        # Проверяем, существует ли уже администратор
        admin = User.query.filter_by(email='admin@example.com').first()
        
        if admin:
            print("Администратор уже существует!")
            admin.is_admin = True
            admin.password_hash = hash_password('admin123')
            db.session.commit()
            print("Права администратора обновлены!")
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
            print("Администратор создан успешно!")
            print("Email: admin@example.com")
            print("Password: admin123")
        
        # Показываем всех администраторов
        admins = User.query.filter_by(is_admin=True).all()
        print(f"\nВсего администраторов: {len(admins)}")
        for admin in admins:
            print(f"- {admin.username} ({admin.email})")

if __name__ == '__main__':
    create_admin()