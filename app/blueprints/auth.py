from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models.user import User

auth_bp = Blueprint("auth", __name__, template_folder="../templates/auth")

@auth_bp.route("/signin", methods=["GET", "POST"])
def signin():
    # 👇 Paso 4: si ya está autenticado, redirigir según rol
    if current_user.is_authenticated:
        return redirect(url_for("admin.index") if current_user.rol == "admin" else url_for("catalog.list"))

    if request.method == "POST":
        correo = request.form["correo"]
        password = request.form["password"]
        user = User.query.filter_by(correo=correo).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Sesión iniciada correctamente", "success")
            # Si es admin, lo llevamos al panel
            return redirect(url_for("admin.index") if user.rol == "admin" else url_for("catalog.list"))
        flash("Credenciales incorrectas", "danger")
    return render_template("auth/signin.html")

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        user = User(
            nombre=request.form["nombre"],
            ci=request.form["ci"],
            telefono=request.form.get("telefono", ""),
            correo=request.form["correo"],
            direccion=request.form.get("direccion", ""),
            rol="usuario"
        )
        user.set_password(request.form["password"])
        db.session.add(user)
        db.session.commit()
        flash("Cuenta creada. Ahora inicia sesión.", "success")
        return redirect(url_for("auth.signin"))
    return render_template("auth/signup.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada", "info")
    return redirect(url_for("auth.signin"))
