import database
from werkzeug.security import generate_password_hash


def create_annonce(user_id: int, title: str, city: str, price: int, description: str, image_filename: str = "default.jpg") -> int:
    """Valide les champs de l'annonce et appelle database.py pour l'enregistrer."""
    if not user_id:
        raise ValueError("Utilisateur non identifié.")
    if not title or not title.strip():
        raise ValueError("Le titre est obligatoire.")
    if not city or not city.strip():
        raise ValueError("La ville est obligatoire.")
    if not description or not description.strip():
        raise ValueError("La description est obligatoire.")

    try:
        price_int = int(price)
    except (TypeError, ValueError):
        raise ValueError("Le prix doit être un nombre entier.")

    if price_int < 0:
        raise ValueError("Le prix ne peut pas être négatif.")

    filename = image_filename.strip() if image_filename and image_filename.strip() else "default.jpg"

    return database.insert_annonce(
        user_id=user_id,
        title=title.strip(),
        city=city.strip(),
        price=price_int,
        description=description.strip(),
        image_filename=filename
    )


def delete_annonce(annonce_id: int, user_id: int) -> bool:
    """Vérifie les identifiants et demande la suppression à database.py."""
    if not annonce_id or not user_id:
        return False

    return database.remove_annonce(annonce_id=int(annonce_id), user_id=int(user_id))


def create_user(name: str, email: str, password: str) -> bool:
    """
    Rôle : Valider les données d'inscription, chiffrer le mot de passe et créer le compte.
    Retourne : True si le compte est créé, False si l'email est déjà utilisé.
    """
    if not name or not name.strip():
        raise ValueError("Le nom est obligatoire.")
    if not email or not email.strip():
        raise ValueError("L'email est obligatoire.")
    if not password or len(password) < 4:
        raise ValueError("Le mot de passe doit contenir au moins 4 caractères.")

    # Vérification dans la base que l'email n'est pas déjà pris
    if database.get_user_by_email(email.strip()):
        return False

    # Chiffrement du mot de passe (on ne stocke jamais un mot de passe en clair)
    password_hash = generate_password_hash(password)

    database.insert_user(
        name=name.strip(),
        email=email.strip(),
        password_hash=password_hash
    )
    return True


def update_annonce(annonce_id: int, user_id: int, title: str, city: str, price: int, description: str, image_filename: str = None) -> bool:
    """
    Rôle : Vérifier que les nouvelles infos de l'annonce sont valides avant de les enregistrer.
    Retourne : True si la mise à jour a réussi, False sinon.
    """
    if not annonce_id or not user_id:
        raise ValueError("Annonce ou utilisateur non identifié.")
    if not title or not title.strip():
        raise ValueError("Le titre est obligatoire.")
    if not city or not city.strip():
        raise ValueError("La ville est obligatoire.")
    if not description or not description.strip():
        raise ValueError("La description est obligatoire.")

    try:
        price_int = int(price)
    except (TypeError, ValueError):
        raise ValueError("Le prix doit être un nombre entier.")

    if price_int < 0:
        raise ValueError("Le prix ne peut pas être négatif.")

    filename = image_filename.strip() if image_filename and image_filename.strip() else None

    return database.update_annonce(
        annonce_id=annonce_id,
        user_id=user_id,
        title=title.strip(),
        city=city.strip(),
        price=price_int,
        description=description.strip(),
        image_filename=filename
    )


def get_annonces(
    title: str = "",
    city: str = "",
    prix_min=None,
    prix_max=None,
    order=0
) -> list:
    """
    Rôle : Nettoyer et convertir les paramètres bruts reçus depuis l'URL/formulaire HTML,
           puis appeler database.py pour récupérer les annonces correspondantes.
    Retourne : La liste des annonces filtrées (ou toutes les annonces si aucun filtre n'est rempli).
    """
    # 1. Nettoyage des textes :
    # Si le champ est vide ou ne contient que des espaces ("   "), on le passe à None
    # pour que database.py ignore ce filtre.
    clean_title = title.strip() if title and title.strip() else None
    clean_city = city.strip() if city and city.strip() else None

    # 2. Conversion sécurisée du prix minimum :
    # Les formulaires HTML envoient des chaînes de caractères (ex: "50" ou "").
    # Si le champ est vide ou invalide (ex: "abc"), on le laisse à None au lieu de faire planter le site.
    clean_prix_min = None
    if prix_min is not None and str(prix_min).strip() != "":
        try:
            clean_prix_min = int(prix_min)
        except (TypeError, ValueError):
            clean_prix_min = None

    # 3. Conversion sécurisée du prix maximum (même logique) :
    clean_prix_max = None
    if prix_max is not None and str(prix_max).strip() != "":
        try:
            clean_prix_max = int(prix_max)
        except (TypeError, ValueError):
            clean_prix_max = None

    # 4. Validation de l'ordre de tri :
    # Par défaut, order vaut 0 (plus récent). Si la valeur est invalide, on force le retour à 0.
    try:
        clean_order = int(order) if order is not None and str(order).strip() != "" else 0
    except (TypeError, ValueError):
        clean_order = 0

    if clean_order not in (0, 1, 2):
        clean_order = 0

    # 5. Appel de la requête SQL avec des paramètres propres et typés
    return database.fetch_filtered_annonces(
        title=clean_title,
        city=clean_city,
        prix_min=clean_prix_min,
        prix_max=clean_prix_max,
        order=clean_order
    )
