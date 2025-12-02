from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.publication import Publication
from app.models.review import Review
from app.extensions import db

catalog_bp = Blueprint("catalog", __name__, template_folder="../templates/catalog")

# 📌 Ruta principal del catálogo
@catalog_bp.route("/")
@login_required
def list():
    # --- Filtros de búsqueda ---
    q = request.args.get("q", "")
    categoria = request.args.get("categoria", "")
    ciudad = request.args.get("ciudad", "")

    query = Publication.query
    if q:
        query = query.filter(Publication.titulo.ilike(f"%{q}%"))
    if categoria:
        query = query.filter_by(categoria=categoria)
    if ciudad:
        query = query.filter_by(ciudad=ciudad)

    publicaciones = query.all()

    # --- Carrusel dinámico ---
    # Top 3 publicaciones destacadas (marcadas por admin) o mejor puntuadas
    carrusel = Publication.query.filter_by(destacada=True).limit(3).all()

    return render_template(
        "catalog/list.html",
        publicaciones=publicaciones,
        carrusel=carrusel,
        q=q,
        categoria=categoria,
        ciudad=ciudad
    )

# 📌 Detalle de una publicación
@catalog_bp.route("/<int:id>")
def detail(id):
    publicacion = Publication.query.get_or_404(id)
    return render_template("catalog/detail.html", publicacion=publicacion)

# 📌 Agregar reseña a una publicación
@catalog_bp.route("/<int:id>/review", methods=["POST"])
@login_required
def add_review(id):
    publicacion = Publication.query.get_or_404(id)
    comentario = request.form["comentario"]
    puntuacion = int(request.form["puntuacion"])

    reseña = Review(
        usuario_id=current_user.id,
        publicacion_id=publicacion.id,
        comentario=comentario,
        puntuacion=puntuacion
    )
    db.session.add(reseña)
    db.session.commit()

    flash("Reseña agregada correctamente", "success")
    return redirect(url_for("catalog.detail", id=id))
