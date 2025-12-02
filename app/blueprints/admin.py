from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models.publication import Publication
from app.models.admin import Admin
from app.models.reservation import Reservation
from app.models.user import User
import os
from werkzeug.utils import secure_filename

admin_bp = Blueprint("admin", __name__, template_folder="../templates/admin")

# Carpeta donde se guardan las imágenes
UPLOAD_FOLDER = "app/static/img"

def admin_required(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.rol != "admin":
            flash("Acceso restringido solo para administradores", "danger")
            return redirect(url_for("auth.signin"))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@admin_bp.route("/reservas")
@login_required
@admin_required
def reservas():
    reservas = Reservation.query.all()
    return render_template("admin/reservas.html", reservas=reservas)

@admin_bp.route("/")
@login_required
@admin_required
def index():
    publicaciones = Publication.query.all()
    return render_template("admin/index.html", publicaciones=publicaciones)

@admin_bp.route("/create", methods=["GET", "POST"])
@login_required
@admin_required
def create():
    if request.method == "POST":
        # Manejo de imagen
        imagen_file = request.files.get("imagen")
        imagen_url = None
        if imagen_file and imagen_file.filename != "":
            filename = secure_filename(imagen_file.filename)
            path = os.path.join(current_app.root_path, UPLOAD_FOLDER, filename)
            imagen_file.save(path)
            imagen_url = f"img/{filename}"  # ruta relativa dentro de static

        pub = Publication(
            titulo=request.form["titulo"],
            descripcion=request.form["descripcion"],
            ciudad=request.form["ciudad"],
            categoria=request.form["categoria"],
            direccion=request.form["direccion"],
            habitaciones=int(request.form.get("habitaciones", 0)),
            banos=int(request.form.get("banos", 0)),
            cocina=bool(request.form.get("cocina")),
            garaje=bool(request.form.get("garaje")),
            area_m2=float(request.form.get("area_m2", 0)),
            precio=float(request.form["precio"]),
            estado=request.form.get("estado", "disponible"),
            imagen_url=imagen_url
        )
        db.session.add(pub)
        db.session.commit()
        flash("Publicación creada correctamente", "success")
        return redirect(url_for("admin.index"))
    return render_template("admin/create.html")

@admin_bp.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit(id):
    pub = Publication.query.get_or_404(id)
    if request.method == "POST":
        pub.titulo = request.form["titulo"]
        pub.descripcion = request.form["descripcion"]
        pub.ciudad = request.form["ciudad"]
        pub.categoria = request.form["categoria"]
        pub.direccion = request.form["direccion"]
        pub.habitaciones = int(request.form.get("habitaciones", 0))
        pub.banos = int(request.form.get("banos", 0))
        pub.cocina = bool(request.form.get("cocina"))
        pub.garaje = bool(request.form.get("garaje"))
        pub.area_m2 = float(request.form.get("area_m2", 0))
        pub.precio = float(request.form["precio"])
        pub.estado = request.form.get("estado", "disponible")

        # Manejo de nueva imagen
        imagen_file = request.files.get("imagen")
        if imagen_file and imagen_file.filename != "":
            filename = secure_filename(imagen_file.filename)
            path = os.path.join(current_app.root_path, UPLOAD_FOLDER, filename)
            imagen_file.save(path)
            pub.imagen_url = f"img/{filename}"  # reemplaza la ruta

        db.session.commit()
        flash("Publicación actualizada", "success")
        return redirect(url_for("admin.index"))
    return render_template("admin/edit.html", pub=pub)

@admin_bp.route("/delete/<int:id>")
@login_required
@admin_required
def delete(id):
    pub = Publication.query.get_or_404(id)
    db.session.delete(pub)
    db.session.commit()
    flash("Publicación eliminada", "info")
    return redirect(url_for("admin.index"))

@admin_bp.route("/admins", methods=["GET", "POST"])
@login_required
@admin_required
def admins():
    if request.method == "POST":
        admin = Admin(
            nombre=request.form["nombre"],
            nombre_usuario=request.form["nombre_usuario"],
            correo=request.form.get("correo","")
        )
        admin.set_password(request.form["password"])
        db.session.add(admin)
        db.session.commit()
        flash("Administrador agregado", "success")
        return redirect(url_for("admin.admins"))
    admins = Admin.query.all()
    return render_template("admin/admins.html", admins=admins)

@admin_bp.route("/reservas/aceptar/<int:id>")
@login_required
@admin_required
def aceptar_reserva(id):
    reserva = Reservation.query.get_or_404(id)
    reserva.estado = "aceptada"
    reserva.publicacion.estado = "ocupada"  # la vivienda pasa a ocupada
    db.session.commit()
    flash("Reserva aceptada y vivienda marcada como ocupada", "success")
    return redirect(url_for("admin.reservas"))

@admin_bp.route("/reservas/cancelar/<int:id>")
@login_required
@admin_required
def cancelar_reserva(id):
    reserva = Reservation.query.get_or_404(id)
    reserva.estado = "cancelada"
    reserva.publicacion.estado = "disponible"  # vuelve a estar disponible
    db.session.commit()
    flash("Reserva cancelada y vivienda disponible nuevamente", "info")
    return redirect(url_for("admin.reservas"))

# 👉 Ruta para marcar como destacada
@admin_bp.route("/destacar/<int:id>")
@login_required
@admin_required
def destacar(id):
    pub = Publication.query.get_or_404(id)
    pub.destacada = True
    db.session.commit()
    flash("Publicación marcada como destacada", "success")
    return redirect(url_for("admin.index"))

# 👉 Ruta para quitar destacada
@admin_bp.route("/quitar_destacada/<int:id>")
@login_required
@admin_required
def quitar_destacada(id):
    pub = Publication.query.get_or_404(id)
    pub.destacada = False
    db.session.commit()
    flash("Publicación ya no es destacada", "info")
    return redirect(url_for("admin.index"))
