import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
import crud
import database

app = Flask(__name__)
app.secret_key = "cle_secrete_lebonimag_dev"
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


@app.route("/")
def index():
    # Récupération des filtres depuis l'URL (ex: /?title=velo&city=Grenoble&prix_min=10&prix_max=100&order=1)
    title = request.args.get("title", "")
    city = request.args.get("city", "")
    prix_min = request.args.get("prix_min")
    prix_max = request.args.get("prix_max")
    order = request.args.get("order", 0)

    # Appel à crud.py pour récupérer les annonces filtrées et triées
    annonces = crud.get_annonces(
        title=title,
        city=city,
        prix_min=prix_min,
        prix_max=prix_max,
        order=order
    )
    return render_template("index.html", annonces=annonces)


@app.route("/inscription", methods=["GET", "POST"])
def inscription():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        try:
            # Tente de créer le compte (chiffre le mot de passe et vérifie que l'email est libre)
            if crud.create_user(name=name, email=email, password=password):
                flash("Compte créé avec succès ! Tu peux maintenant te connecter.")
                return redirect(url_for("connexion"))
            else:
                flash("Cet email est déjà utilisé.")
        except ValueError as e:
            flash(str(e))

    return render_template("inscription.html")


@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    return render_template("connexion.html")


@app.route("/annonces/nouvelle", methods=["GET", "POST"])
def creer_annonce():
    if "user_id" not in session:
        return redirect(url_for("connexion"))

    if request.method == "POST":
        title = request.form.get("title")
        city = request.form.get("city")
        price = request.form.get("price")
        description = request.form.get("description")

        image_filename = "default.jpg"
        file = request.files.get("image")
        if file and file.filename:
            image_filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], image_filename))

        try:
            crud.create_annonce(
                user_id=session["user_id"],
                title=title,
                city=city,
                price=price,
                description=description,
                image_filename=image_filename
            )
            return redirect(url_for("index"))
        except ValueError as e:
            flash(str(e))

    return render_template("form.html")


@app.route("/annonce/<int:annonce_id>/modifier", methods=["GET", "POST"])
def modifier_annonce(annonce_id):
    # 1. Vérifie que l'utilisateur est bien connecté
    if "user_id" not in session:
        return redirect(url_for("connexion"))

    # 2. Récupère l'annonce en base et vérifie qu'elle appartient bien à l'utilisateur connecté
    annonce = database.get_annonce_by_id(annonce_id)
    if not annonce or annonce["user_id"] != session["user_id"]:
        return redirect(url_for("index"))

    # 3. Si le formulaire de modification est envoyé (POST)
    if request.method == "POST":
        title = request.form.get("title")
        city = request.form.get("city")
        price = request.form.get("price")
        description = request.form.get("description")

        # Si une nouvelle image est envoyée, on la sauvegarde ; sinon None conserve l'ancienne
        image_filename = None
        file = request.files.get("image")
        if file and file.filename:
            image_filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], image_filename))

        try:
            crud.update_annonce(
                annonce_id=annonce_id,
                user_id=session["user_id"],
                title=title,
                city=city,
                price=price,
                description=description,
                image_filename=image_filename
            )
            return redirect(url_for("index"))
        except ValueError as e:
            flash(str(e))

    # 4. Affichage du formulaire pré-rempli avec les données actuelles de l'annonce
    return render_template("modifier.html", annonce=annonce)


@app.route("/annonces/<int:annonce_id>/supprimer", methods=["POST"])
def supprimer_annonce(annonce_id):
    if "user_id" not in session:
        return redirect(url_for("connexion"))

    crud.delete_annonce(annonce_id=annonce_id, user_id=session["user_id"])
    return redirect(url_for("index"))


@app.route("/ajouter", methods=["GET", "POST"])
def ajouter():
    return render_template("ajouter.html")


@app.route("/profil")
def profil():
    return render_template("profil.html")


@app.route("/annonce/<int:annonce_id>")
def detail_annonce(annonce_id):
    return render_template("detail.html")


@app.route("/mes-annonces")
def mes_annonces():
    return render_template("mes_annonces.html")


if __name__ == "__main__":
    app.run(debug=True)
