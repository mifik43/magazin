from internet_shop import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 ЗАПУСК ИНТЕРНЕТ-МАГАЗИНА TECHSHOP")
    print("=" * 60)
    print("📡 Сервер будет доступен по адресу: http://localhost:5000")
    print("\n👑 ТЕСТОВЫЕ УЧЕТНЫЕ ЗАПИСИ:")
    print("  • 👑 Администратор: admin@example.com / admin123")
    print("  • 👔 Менеджер: manager@example.com / manager123")
    print("  • 👤 Пользователь: test@example.com / test123")
    print("\n🔧 ПРАВА ДОСТУПА:")
    print("  • Администратор: полный доступ ко всем функциям")
    print("  • Менеджер: добавление и редактирование товаров")
    print("  • Пользователь: покупки, корзина, личный кабинет")
    print("\n📁 АДМИН-ПАНЕЛЬ:")
    print("  • /admin - панель управления")
    print("  • /admin/products - управление товарами")
    print("  • /admin/users - управление пользователями")
    print("  • /manager - панель менеджера")
    print("=" * 60)
    print("\n⚡ Запуск сервера...")
    
    app.run(debug=True, host='0.0.0.0', port=5000)