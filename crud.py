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
    # 1. Vérification que les champs ne sont pas vides (.strip() enlève les espaces inutiles)
    if not name or not name.strip():
        raise ValueError("Le nom est obligatoire.")
    if not email or not email.strip():
        raise ValueError("L'email est obligatoire.")
    if not password or len(password) < 4:
        raise ValueError("Le mot de passe doit contenir au moins 4 caractères.")

    # 2. Vérification dans la base que l'email n'est pas déjà pris
    if database.get_user_by_email(email.strip()):
        return False

    # 3. Chiffrement du mot de passe (on ne stocke jamais un mot de passe en clair)
    password_hash = generate_password_hash(password)

    # 4. Enregistrement en base via database.py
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
    # 1. Vérification des identifiants et des champs obligatoires
    if not annonce_id or not user_id:
        raise ValueError("Annonce ou utilisateur non identifié.")
    if not title or not title.strip():
        raise ValueError("Le titre est obligatoire.")
    if not city or not city.strip():
        raise ValueError("La ville est obligatoire.")
    if not description or not description.strip():
        raise ValueError("La description est obligatoire.")

    # 2. Vérification que le prix est bien un nombre entier positif
    try:
        price_int = int(price)
    except (TypeError, ValueError):
        raise ValueError("Le prix doit être un nombre entier.")

    if price_int < 0:
        raise ValueError("Le prix ne peut pas être négatif.")

    # 3. Nettoyage du nom de fichier image (None si aucune nouvelle image n'a été fournie)
    filename = image_filename.strip() if image_filename and image_filename.strip() else None

    # 4. Envoi des données propres à database.py pour la mise à jour SQL
    return database.update_annonce(
        annonce_id=annonce_id,
        user_id=user_id,
        title=title.strip(),
        city=city.strip(),
        price=price_int,
        description=description.strip(),
        image_filename=filename
    )
