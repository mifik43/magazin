#!/bin/bash

# Создаем структуру каталогов
mkdir -p internet_shop/{static/{css,js,images},templates,models,routes,forms,utils}

# Создаем основные файлы
touch internet_shop/__init__.py
touch internet_shop/app.py
touch internet_shop/config.py
touch internet_shop/requirements.txt
touch internet_shop/.env.example
touch internet_shop/.gitignore

# Создаем файлы в подкаталогах
touch internet_shop/models/__init__.py
touch internet_shop/models/models.py
touch internet_shop/routes/__init__.py
touch internet_shop/routes/main.py
touch internet_shop/routes/products.py
touch internet_shop/routes/auth.py
touch internet_shop/routes/cart.py
touch internet_shop/forms/__init__.py
touch internet_shop/forms/forms.py
touch internet_shop/utils/__init__.py
touch internet_shop/utils/helpers.py

# Создаем шаблоны
touch internet_shop/templates/base.html
touch internet_shop/templates/index.html
touch internet_shop/templates/products.html
touch internet_shop/templates/product_detail.html
touch internet_shop/templates/cart.html
touch internet_shop/templates/login.html
touch internet_shop/templates/register.html

# Создаем статические файлы
touch internet_shop/static/css/style.css
touch internet_shop/static/js/main.js

# Создаем README
touch internet_shop/README.md

echo "Структура проекта создана!"