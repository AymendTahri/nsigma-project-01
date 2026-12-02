from werkzeug.security import check_password_hash, generate_password_hash
import database


def _validate_annonce_fields(title: str, city: str, price: int, description: str) -> tuple[str, str, int, str]:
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

    return title.strip(), city.strip(), price_int, description.strip()


def create_annonce(
    user_id: int,
    title: str,
    city: str,
    price: int,
    description: str,
    image_filename: str = "default.jpg",
) -> int:
    """Valide les champs d'une annonce et l'enregistre en base."""
    if not user_id:
        raise ValueError("Utilisateur non identifié.")

    clean_title, clean_city, price_int, clean_desc = _validate_annonce_fields(
        title, city, price, description
    )
    filename = (
        image_filename.strip()
        if image_filename and image_filename.strip()
        else "default.jpg"
    )

    return database.insert_annonce(
        user_id=int(user_id),
        title=clean_title,
        city=clean_city,
        price=price_int,
        description=clean_desc,
        image_filename=filename,
    )


def delete_annonce(annonce_id: int, user_id: int) -> bool:
    """Supprime l'annonce si l'identifiant et l'utilisateur sont valides."""
    if not annonce_id or not user_id:
        return False
    return database.remove_annonce(annonce_id=int(annonce_id), user_id=int(user_id))


def update_annonce(
    annonce_id: int,
    user_id: int,
    title: str,
    city: str,
    price: int,
    description: str,
    image_filename: str = None,
) -> bool:
    """Valide les nouvelles données et met à jour l'annonce."""
    if not annonce_id or not user_id:
        raise ValueError("Annonce ou utilisateur non identifié.")

    clean_title, clean_city, price_int, clean_desc = _validate_annonce_fields(
        title, city, price, description
    )
    filename = (
        image_filename.strip()
        if image_filename and image_filename.strip()
        else None
    )

    return database.update_annonce(
        annonce_id=int(annonce_id),
        user_id=int(user_id),
        title=clean_title,
        city=clean_city,
        price=price_int,
        description=clean_desc,
        image_filename=filename,
    )


def get_annonce(annonce_id: int) -> dict | None:
    """Récupère une annonce par son ID."""
    if not annonce_id:
        return None
    return database.get_annonce_by_id(int(annonce_id))


def get_all_annonces() -> list[dict]:
    """Récupère la liste de toutes les annonces."""
    return database.list_annonces()


def filter_annonces(
    query: str | None = None,
    city: str | None = None,
    min_price: str | None = None,
    max_price: str | None = None,
    sort: str = "0",
    available_only: bool = False,
) -> list[dict]:
    annonces = database.list_annonces()
    query = (query or "").strip().lower()
    city = (city or "").strip().lower()

    try:
        min_value = int(min_price) if min_price not in (None, "") else None
    except (TypeError, ValueError):
        min_value = None
    try:
        max_value = int(max_price) if max_price not in (None, "") else None
    except (TypeError, ValueError):
        max_value = None

    def matches(annonce: dict) -> bool:
        if query and query not in f"{annonce.get('title', '')} {annonce.get('description', '')}".lower():
            return False
        if city and city not in str(annonce.get("city", "")).lower():
            return False
        price = int(annonce.get("price") or 0)
        if min_value is not None and price < min_value:
            return False
        if max_value is not None and price > max_value:
            return False
        if available_only and int(annonce.get("is_sold") or 0) == 1:
            return False
        return True

    filtered = [annonce for annonce in annonces if matches(annonce)]
    if sort == "1":
        return sorted(filtered, key=lambda a: int(a.get("price") or 0))
    if sort == "2":
        return sorted(filtered, key=lambda a: int(a.get("price") or 0), reverse=True)
    return filtered


def get_user_annonces(user_id: int) -> list[dict]:
    """Récupère les annonces d'un utilisateur."""
    if not user_id:
        return []
    return database.get_annonces_by_user(int(user_id))


def create_user(name: str, email: str, password: str) -> bool:
    """Crée un compte utilisateur si l'email n'est pas déjà pris."""
    if not name or not name.strip():
        raise ValueError("Le nom est obligatoire.")
    if not email or not email.strip():
        raise ValueError("L'email est obligatoire.")
    if not password or len(password) < 4:
        raise ValueError("Le mot de passe doit contenir au moins 4 caractères.")

    clean_email = email.strip().lower()
    if database.get_user_by_email(clean_email):
        return False

    password_hash = generate_password_hash(password)
    database.insert_user(
        name=name.strip(),
        email=clean_email,
        password_hash=password_hash,
    )
    return True


def authenticate_user(email: str, password: str) -> dict | None:
    """Vérifie email + mot de passe et retourne l'utilisateur si valide, sinon None."""
    if not email or not password:
        return None

    user = database.get_user_by_email(email.strip().lower())
    if not user:
        return None

    stored_hash = user.get("password_hash")
    if not stored_hash or not check_password_hash(stored_hash, password):
        return None

    return user


def get_user(user_id: int) -> dict | None:
    if not user_id:
        return None
    return database.get_user_by_id(int(user_id))


def get_public_user(user_id: int) -> dict | None:
    if not user_id:
        return None
    return database.get_public_user_by_id(int(user_id))


def update_user(user_id: int, name: str, email: str) -> bool:
    if not name or not name.strip():
        raise ValueError("Le nom est obligatoire.")
    if not email or not email.strip():
        raise ValueError("L'email est obligatoire.")

    clean_email = email.strip().lower()
    existing = database.get_user_by_email(clean_email)
    if existing and int(existing["id"]) != int(user_id):
        raise ValueError("Cet email est déjà utilisé.")
    return database.update_user(int(user_id), name.strip(), clean_email)

def set_annonce_sold(annonce_id: int, user_id: int, is_sold: bool | int) -> bool:
    """Marque une annonce comme vendue (True/1) ou disponible (False/0)."""
    if not annonce_id or not user_id:
        return False

    sold_int = 1 if bool(is_sold) else 0
    return database.update_annonce_sold(
        annonce_id=int(annonce_id),
        user_id=int(user_id),
        is_sold=sold_int,
    )