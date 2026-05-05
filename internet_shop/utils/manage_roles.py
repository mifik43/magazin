import sys
import os
import hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from internet_shop import create_app, db
from internet_shop.models.models import User, UserRole

app = create_app()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def list_users():
    """Список всех пользователей с ролями"""
    with app.app_context():
        users = User.query.all()
        print("\n📋 Список пользователей:")
        print("-" * 70)
        print(f"{'ID':<3} {'Имя':<15} {'Email':<25} {'Роль':<12} {'Создан':<10}")
        print("-" * 70)
        for user in users:
            role_display = {
                'user': '👤 Пользователь',
                'manager': '👔 Менеджер',
                'admin': '👑 Администратор'
            }.get(user.role, user.role)
            
            print(f"{user.id:<3} {user.username:<15} {user.email:<25} {role_display:<12} {user.created_at.strftime('%d.%m.%Y')}")
        print("-" * 70)

def change_role(user_id, new_role):
    """Изменение роли пользователя"""
    with app.app_context():
        user = User.query.get(user_id)
        if not user:
            print(f"❌ Пользователь с ID {user_id} не найден")
            return
        
        if new_role not in [r.value for r in UserRole]:
            print(f"❌ Некорректная роль. Допустимые: {[r.value for r in UserRole]}")
            return
        
        old_role = user.role
        user.role = new_role
        db.session.commit()
        
        role_names = {
            'user': 'пользователя',
            'manager': 'менеджера',
            'admin': 'администратора'
        }
        
        print(f"✅ Роль пользователя {user.username} изменена с '{old_role}' на '{new_role}'")
        print(f"   Теперь у него права {role_names.get(new_role, new_role)}")

def create_user(username, email, password, role='user'):
    """Создание нового пользователя"""
    with app.app_context():
        # Проверяем, существует ли пользователь
        existing = User.query.filter_by(email=email).first()
        if existing:
            print(f"❌ Пользователь с email {email} уже существует")
            return
        
        user = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            role=role
        )
        db.session.add(user)
        db.session.commit()
        
        print(f"✅ Создан новый пользователь:")
        print(f"   Имя: {username}")
        print(f"   Email: {email}")
        print(f"   Роль: {role}")
        print(f"   Пароль: {password}")

if __name__ == '__main__':
    print("🛠️  Утилита управления ролями пользователей")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("\nИспользование:")
        print("  python manage_roles.py list               - Список всех пользователей")
        print("  python manage_roles.py change <id> <role> - Изменить роль пользователя")
        print("  python manage_roles.py create <name> <email> <pass> [role] - Создать пользователя")
        print("\nПримеры:")
        print("  python manage_roles.py list")
        print("  python manage_roles.py change 2 manager")
        print("  python manage_roles.py create newuser user@mail.ru password123 manager")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'list':
        list_users()
    elif command == 'change' and len(sys.argv) == 4:
        user_id = int(sys.argv[2])
        new_role = sys.argv[3]
        change_role(user_id, new_role)
    elif command == 'create' and len(sys.argv) >= 5:
        username = sys.argv[2]
        email = sys.argv[3]
        password = sys.argv[4]
        role = sys.argv[5] if len(sys.argv) > 5 else 'user'
        create_user(username, email, password, role)
    else:
        print("❌ Неверная команда или параметры")