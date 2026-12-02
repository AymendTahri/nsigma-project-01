import os
import secrets
from pathlib import Path
from flask import Flask, flash, redirect, render_template, request, session, url_for
import crud
from database import _execute
import storage

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


@app.route("/")
def index():
    annonces = crud.filter_annonces(
        query=request.args.get("q"),
        city=request.args.get("city"),
        min_price=request.args.get("min_price"),
        max_price=request.args.get("max_price"),
        sort=request.args.get("sort", "0"),
        available_only=request.args.get("available_only") == "1",
    )
    return render_template("index.html", annonces=annonces)


@app.route("/annonces/nouvelle", methods=["GET", "POST"])
@app.route("/ajouter", methods=["GET", "POST"])
def creer_annonce():
    if "user_id" not in session:
        return redirect(url_for("connexion"))

    if request.method == "POST":
        try:
            image_filename = storage.upload_image(request.files.get("image"))
            crud.create_annonce(
                user_id=session["user_id"],
                title=request.form.get("title"),
                city=request.form.get("city"),
                price=request.form.get("price"),
                description=request.form.get("description"),
                image_filename=image_filename,
            )
            return redirect(url_for("index"))
        except (ValueError, RuntimeError) as e:
            flash(str(e), "error")

    return render_template("ajouter.html")


@app.route("/annonces/<int:annonce_id>/supprimer", methods=["POST"])
@app.route("/annonce/<int:annonce_id>/supprimer", methods=["POST"])
def supprimer_annonce(annonce_id):
    if "user_id" not in session:
        return redirect(url_for("connexion"))

    crud.delete_annonce(annonce_id=annonce_id, user_id=session["user_id"])
    if request.form.get("return_to") == "mes_annonces":
        return redirect(url_for("mes_annonces"))
    return redirect(url_for("index"))


@app.route("/annonce/<int:annonce_id>/modifier", methods=["GET", "POST"])
def modifier_annonce(annonce_id):
    if "user_id" not in session:
        return redirect(url_for("connexion"))

    annonce = crud.get_annonce(annonce_id)
    if not annonce:
        flash("Annonce introuvable.")
        return redirect(url_for("index"))

    if annonce["user_id"] != session["user_id"]:
        flash("Vous ne pouvez pas modifier cette annonce.")
        return redirect(url_for("detail_annonce", annonce_id=annonce_id))

    if request.method == "POST":
        file = request.files.get("image")
        try:
            image_filename = (
                storage.upload_image(file) if (file and file.filename) else None
            )
            updated = crud.update_annonce(
                annonce_id=annonce_id,
                user_id=session["user_id"],
                title=request.form.get("title"),
                city=request.form.get("city"),
                price=request.form.get("price"),
                description=request.form.get("description"),
                image_filename=image_filename,
            )
            if not updated:
                flash("Modification impossible.")
                return redirect(url_for("mes_annonces"))
            crud.set_annonce_sold(
                annonce_id=annonce_id,
                user_id=session["user_id"],
                is_sold=request.form.get("is_sold") in ("1", "true", "on"),
            )
            return redirect(url_for("detail_annonce", annonce_id=annonce_id))
        except (ValueError, RuntimeError) as e:
            flash(str(e), "error")

    return render_template("modifier.html", annonce=annonce)


@app.route("/annonce/<int:annonce_id>/vendu", methods=["POST"])
@app.route("/annonce/<int:annonce_id>/toggle-sold", methods=["POST"])
def marquer_annonce_vendue(annonce_id):
    if "user_id" not in session:
        return redirect(url_for("connexion"))

    annonce = crud.get_annonce(annonce_id)
    if not annonce or annonce["user_id"] != session["user_id"]:
        flash("Action impossible.", "error")
        return redirect(url_for("index"))
    is_sold = request.form.get("is_sold")
    if is_sold is None:
        is_sold = "1" if int(annonce.get("is_sold") or 0) == 0 else "0"
    sold_value = str(is_sold) in ("1", "true", "True", "on")
    crud.set_annonce_sold(
        annonce_id=annonce_id,
        user_id=session["user_id"],
        is_sold=sold_value,
    )
    return redirect(url_for("mes_annonces"))


@app.route("/annonce/<int:annonce_id>")
def detail_annonce(annonce_id):
    annonce = crud.get_annonce(annonce_id)
    if not annonce:
        flash("Annonce introuvable.")
        return redirect(url_for("index"))
    return render_template("detail.html", annonce=annonce)


@app.route("/vendeur/<int:user_id>")
def profil_vendeur(user_id):
    user = crud.get_public_user(user_id)
    if not user:
        flash("Vendeur introuvable.")
        return redirect(url_for("index"))
    annonces = crud.get_user_annonces(user_id)
    return render_template("vendeur.html", user=user, annonces=annonces)


@app.route("/mes_annonces")
def mes_annonces():
    if "user_id" not in session:
        return redirect(url_for("connexion"))
    user_annonces = crud.get_user_annonces(session["user_id"])
    annonces = user_annonces
    status = request.args.get("status", "all")
    query = (request.args.get("q") or "").strip().lower()
    if status == "available":
        annonces = [a for a in annonces if int(a.get("is_sold") or 0) == 0]
    elif status == "sold":
        annonces = [a for a in annonces if int(a.get("is_sold") or 0) == 1]
    if query:
        annonces = [
            a for a in annonces
            if query in f"{a.get('title', '')} {a.get('city', '')} {a.get('description', '')}".lower()
        ]
    nb_total = len(user_annonces)
    nb_disponibles = sum(int(a.get("is_sold") or 0) == 0 for a in user_annonces)
    nb_vendues = nb_total - nb_disponibles
    return render_template(
        "mes_annonces.html",
        annonces=annonces,
        nb_total=nb_total,
        nb_disponibles=nb_disponibles,
        nb_vendues=nb_vendues,
    )


@app.route("/inscription", methods=["GET", "POST"])
def inscription():
    if request.method == "POST":
        if request.form.get("password") != request.form.get("password_confirmation"):
            flash("Les mots de passe ne correspondent pas.", "error")
            return render_template("inscription.html")
        try:
            created = crud.create_user(
                name=request.form.get("name"),
                email=request.form.get("email"),
                password=request.form.get("password"),
            )
            if not created:
                flash("Cet email est déjà utilisé.")
                return render_template("inscription.html")
            flash("Compte créé, vous pouvez vous connecter.")
            return redirect(url_for("connexion"))
        except ValueError as e:
            flash(str(e))

    return render_template("inscription.html")


@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "POST":
        user = crud.authenticate_user(
            email=request.form.get("email"),
            password=request.form.get("password"),
        )
        if not user:
            flash("Email ou mot de passe incorrect.")
            return render_template("connexion.html")

        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        return redirect(url_for("index"))

    return render_template("connexion.html")


@app.route("/deconnexion", methods=["POST"])
def deconnexion():
    session.clear()
    return redirect(url_for("index"))


@app.route("/profil", methods=["GET", "POST"])
def profil():
    if "user_id" not in session:
        return redirect(url_for("connexion"))
    user = crud.get_user(session["user_id"])
    if request.method == "POST":
        try:
            if crud.update_user(
                user_id=session["user_id"],
                name=request.form.get("name"),
                email=request.form.get("email"),
            ):
                session["user_name"] = request.form.get("name").strip()
                flash("Profil mis à jour.", "success")
                return redirect(url_for("profil"))
        except ValueError as e:
            flash(str(e), "error")
        user = crud.get_user(session["user_id"])
    annonces = crud.get_user_annonces(session["user_id"])
    return render_template(
        "profil.html",
        user=user,
        nb_total=len(annonces),
        nb_disponibles=sum(int(a.get("is_sold") or 0) == 0 for a in annonces),
        nb_vendues=sum(int(a.get("is_sold") or 0) == 1 for a in annonces),
    )


@app.route("/health/db")
def health_db():
    try:
        rs = _execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in rs.rows]
        return {"status": "ok", "tables": tables}, 200
    except Exception as e:
        return {"status": "error", "detail": str(e)}, 500


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")