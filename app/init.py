# app/__init__.py
from flask import Flask
from .extensions import db, login_manager

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    app.config["SECRET_KEY"] = "cambia-esto"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///alquiler.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Inicializa extensiones
    db.init_app(app)
    login_manager.init_app(app)

    # Registro de blueprints (los añadiremos en el siguiente paso)
    # from .blueprints.auth import auth_bp
    # from .blueprints.catalog import catalog_bp
    # from .blueprints.admin_panel import admin_bp
    # app.register_blueprint(auth_bp, url_prefix="/auth")
    # app.register_blueprint(catalog_bp, url_prefix="/catalog")
    # app.register_blueprint(admin_bp, url_prefix="/admin")

    return app
