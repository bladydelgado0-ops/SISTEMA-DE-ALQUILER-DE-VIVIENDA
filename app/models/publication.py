from app.extensions import db
from statistics import mean


class Publication(db.Model):
    __tablename__ = "publicaciones"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    ciudad = db.Column(db.String(60), nullable=False)  # requerido
    categoria = db.Column(db.String(40), nullable=False)  # casa | departamento | residencial | hostal
    direccion = db.Column(db.String(200), nullable=False)
    habitaciones = db.Column(db.Integer, default=0)
    banos = db.Column(db.Integer, default=0)
    cocina = db.Column(db.Boolean, default=True)
    garaje = db.Column(db.Boolean, default=False)
    area_m2 = db.Column(db.Float, default=0.0)
    precio = db.Column(db.Float, nullable=False)
    estado = db.Column(db.String(20), default="disponible")  # disponible | reservada | ocupada
    destacada = db.Column(db.Boolean, default=False)
    imagen_url = db.Column(db.String(200), default=None)


    reseñas = db.relationship("Review", backref="publicacion", lazy=True)
    reservas = db.relationship("Reservation", backref="publicacion", lazy=True)
    
    def promedio_puntuacion(self):
        if not self.reseñas:
            return 0
        return round(mean([r.puntuacion for r in self.reseñas]), 1)