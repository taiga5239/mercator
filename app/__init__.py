from flask import Flask
from flask_login import LoginManager
import os

# Создаём login_manager глобально
login_manager = LoginManager()
login_manager.login_view = 'index'  # куда перенаправлять неавторизованных
login_manager.login_message = 'Пожалуйста, войдите в систему'
login_manager.login_message_category = 'warning'

def create_app():
    app = Flask(__name__, 
                static_folder='../static',
                static_url_path='/static',
                template_folder='../templates')
    app.config['SECRET_KEY'] = 'mercatore_secret_key_2024'
    app.config['WTF_CSRF_ENABLED'] = False
    
    # Привязываем login_manager к приложению
    login_manager.init_app(app)
    
    from app import routes
    routes.init_routes(app)
    
    return app
