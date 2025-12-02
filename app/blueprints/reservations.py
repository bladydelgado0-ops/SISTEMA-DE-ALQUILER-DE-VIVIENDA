from flask import Blueprint, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models.reservation import Reservation
from app.models.publication import Publication

reservations_bp = Blueprint("reservations", __name__, template_folder="../templates/reservations")

@reservations_bp.route("/create/<int:id>")
@login_required
def create(id):
    pub = Publication.query.get_or_404(id)

    # Si ya está ocupada o reservada, no permitir otra reserva
    if pub.estado in ["reservada", "ocupada"]:
        flash("Esta vivienda ya está reservada u ocupada", "warning")
        return redirect(url_for("catalog.detail", id=id))

    reserva = Reservation(usuario_id=current_user.id, publicacion_id=pub.id)
    db.session.add(reserva)
    pub.estado = "reservada"  # 👈 cambia estado
    db.session.commit()

    flash("Reserva realizada con éxito", "success")
    return redirect(url_for("catalog.detail", id=id))
