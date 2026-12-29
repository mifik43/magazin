from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from runtime_security import require_secret_key

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class='config.Config'):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.config["SECRET_KEY"] = require_secret_key(app.config.get("SECRET_KEY"))
    
    # Инициализация расширений
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # Регистрация Blueprints
    from internet_shop.routes.main import bp as main_bp
    from internet_shop.routes.products import bp as products_bp
    from internet_shop.routes.auth import bp as auth_bp
    from internet_shop.routes.cart import bp as cart_bp
    from internet_shop.routes.admin import bp as admin_bp
    from internet_shop.routes.manager import bp as manager_bp  
    
    app.register_blueprint(main_bp)
    app.register_blueprint(products_bp, url_prefix='/products')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(cart_bp, url_prefix='/cart')
    app.register_blueprint(admin_bp)
    app.register_blueprint(manager_bp)
    
    # Обработчики ошибок
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('403.html'), 403
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('500.html'), 500
    
    return app