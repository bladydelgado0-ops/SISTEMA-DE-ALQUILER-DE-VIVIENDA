from flask import Flask, request, redirect, url_for
from pathlib import Path
from app.extensions import db, login_manager
from app.models.user import User
from app.models.review import Review

app = Flask(
    __name__,
    instance_relative_config=True,
    template_folder=str(Path("app/templates")),
    static_folder=str(Path("app/static"))
)

# Configuración
app.config["SECRET_KEY"] = "cambia-esto"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///viviendas.db"  # se guarda en instance/
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Extensiones
db.init_app(app)
login_manager.init_app(app)

# Cargar usuario para Flask-Login
from app.models.user import User
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Blueprints
from app.blueprints.auth import auth_bp
from app.blueprints.catalog import catalog_bp
from app.blueprints.reservations import reservations_bp
from app.blueprints.admin import admin_bp

app.register_blueprint(auth_bp, url_prefix="/auth")
app.register_blueprint(catalog_bp, url_prefix="/catalog")
app.register_blueprint(reservations_bp, url_prefix="/reservations")
app.register_blueprint(admin_bp, url_prefix="/admin")

# Context processor (activo)
@app.context_processor
def inject_activate_path():
    def is_active(path):
        return "active" if request.path == path else ""
    return dict(is_active=is_active)

@app.route("/")
def index():
    return redirect(url_for("auth.signin"))


# Home
@app.route("/")
def home():
    return """
        <h1>Sistema de Alquiler</h1>
        <div style='display:flex; gap:12px; margin-top:12px;'>
            <a href='/auth/signin'><button>Iniciar sesión</button></a>
            <a href='/catalog'><button>Ver publicaciones</button></a>
            <a href='/admin'><button>Panel administrador</button></a>
        </div>
    """

# Crear tablas y datos iniciales
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # Admin por defecto (User con rol admin)
        if not User.query.filter_by(correo="admin@upea.bo").first():
            admin = User(
                nombre="Administrador",
                ci="0",
                telefono="",
                correo="admin@upea.bo",
                direccion="",
                rol="admin"
            )
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()

        # Publicaciones demo
        from app.models.publication import Publication
        if not Publication.query.first():
            db.session.add_all([
                Publication(
                    titulo="Casa en Sopocachi",
                    descripcion="Hermosa casa de 3 pisos con jardín.",
                    ciudad="La Paz",
                    categoria="casa",
                    direccion="Av. 20 de Octubre #123",
                    habitaciones=4,
                    banos=3,
                    cocina=True,
                    garaje=True,
                    area_m2=250,
                    precio=150000,
                    estado="disponible"
                ),
                Publication(
                    titulo="Depto en El Alto (cerca UPEA)",
                    descripcion="Departamento moderno con buena vista.",
                    ciudad="El Alto",
                    categoria="departamento",
                    direccion="Zona Villa Esperanza",
                    habitaciones=2,
                    banos=1,
                    cocina=True,
                    garaje=False,
                    area_m2=80,
                    precio=45000,
                    estado="disponible"
                )
            ])
            db.session.commit()

    app.run(debug=True)
