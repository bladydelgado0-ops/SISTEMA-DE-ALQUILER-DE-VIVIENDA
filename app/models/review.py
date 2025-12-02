from app.extensions import db

class Review(db.Model):
    __tablename__ = "reseñas"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    publicacion_id = db.Column(db.Integer, db.ForeignKey("publicaciones.id"), nullable=False)
    comentario = db.Column(db.Text, nullable=False)
    puntuacion = db.Column(db.Integer, nullable=False)  # 1..5
    fecha = db.Column(db.DateTime, default=db.func.current_timestamp())
