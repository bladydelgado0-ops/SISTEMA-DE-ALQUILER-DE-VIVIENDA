from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

class User(UserMixin, db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    ci = db.Column(db.String(20), nullable=False)
    telefono = db.Column(db.String(30))
    correo = db.Column(db.String(120), unique=True, nullable=False)
    direccion = db.Column(db.String(200))
    password_hash = db.Column(db.String(200), nullable=False)
    rol = db.Column(db.String(20), default="usuario")  # usuario | admin

    reservas = db.relationship("Reservation", backref="usuario", lazy=True)
    reseñas = db.relationship("Review", backref="usuario", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
