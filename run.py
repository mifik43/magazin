#!/usr/bin/env python3
"""
Файл для запуска Flask приложения
"""
import sys
import os

# Убедимся, что можем импортировать internet_shop
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from internet_shop import create_app
    print("✓ Модуль internet_shop успешно импортирован")
except ImportError as e:
    print(f"✗ Ошибка импорта: {e}")
    print("Текущая директория:", current_dir)
    print("Содержимое директории:")
    for item in os.listdir(current_dir):
        print(f"  {item}")
    sys.exit(1)

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)