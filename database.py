import os
from pathlib import Path
from dotenv import load_dotenv
from libsql_client import create_client_sync

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)


def _get_turso_url() -> str:
    url = os.getenv("TURSO_DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("Variable d'environnement manquante : TURSO_DATABASE_URL")
    if url.startswith("libsql://"):
        url = "https://" + url[len("libsql://"):]
    return url


def _get_auth_token() -> str:
    token = os.getenv("TURSO_AUTH_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Variable d'environnement manquante : TURSO_AUTH_TOKEN")
    return token


def _rows_to_dicts(result_set) -> list[dict]:
    """Convertit un ResultSet libsql_client en liste de dictionnaires."""
    columns = list(result_set.columns)
    return [dict(zip(columns, row)) for row in result_set.rows]


def _row_to_dict(result_set) -> dict | None:
    """Retourne la première ligne sous forme de dictionnaire, ou None."""
    if not result_set.rows:
        return None
    columns = list(result_set.columns)
    return dict(zip(columns, result_set.rows[0]))


def _execute(sql: str, params: list | tuple | None = None):
    """Exécute une requête SQL sur Turso et ferme proprement le client."""
    client = create_client_sync(url=_get_turso_url(), auth_token=_get_auth_token())
    try:
        args = list(params) if params is not None else []
        return client.execute(sql, args)
    finally:
        client.close()


def init_schema_from_sql(sql_path: str = "init_db.sql") -> None:
    """Exécute un fichier .sql (ex. init_db.sql) sur la base Turso."""
    full_path = Path(__file__).resolve().parent / sql_path
    with open(full_path, "r", encoding="utf-8") as f:
        script = f.read()

    client = create_client_sync(url=_get_turso_url(), auth_token=_get_auth_token())
    try:
        statements = [stmt.strip() for stmt in script.split(";") if stmt.strip()]
        if statements:
            client.batch(statements)
    finally:
        client.close()


def insert_annonce(
    user_id: int,
    title: str,
    city: str,
    price: int,
    description: str,
    image_filename: str,
) -> int:
    """Insère une annonce dans `annonces` et retourne l'ID créé."""
    rs = _execute(
        """
        INSERT INTO annonces (user_id, title, city, price, description, image_filename)
        VALUES (?, ?, ?, ?, ?, ?)
        RETURNING id
        """,
        [user_id, title, city, price, description, image_filename],
    )
    row = _row_to_dict(rs)
    if row and "id" in row:
        return int(row["id"])
    return int(rs.last_insert_rowid or 0)


def remove_annonce(annonce_id: int, user_id: int) -> bool:
    """Supprime l'annonce uniquement si elle appartient à `user_id`."""
    rs = _execute(
        """
        DELETE FROM annonces
        WHERE id = ? AND user_id = ?
        """,
        [annonce_id, user_id],
    )
    return (rs.rows_affected or 0) > 0


def get_annonce_by_id(annonce_id: int) -> dict | None:
    """Retourne une annonce par son ID (avec le nom de l'auteur si jointure possible)."""
    rs = _execute(
        """
        SELECT a.*, u.name AS author_name, u.email AS author_email
        FROM annonces a
        LEFT JOIN users u ON u.id = a.user_id
        WHERE a.id = ?
        """,
        [annonce_id],
    )
    return _row_to_dict(rs)


def list_annonces() -> list[dict]:
    """Retourne toutes les annonces triées de la plus récente à la plus ancienne."""
    rs = _execute(
        """
        SELECT a.*, u.name AS author_name
        FROM annonces a
        LEFT JOIN users u ON u.id = a.user_id
        ORDER BY a.id DESC
        """
    )
    return _rows_to_dicts(rs)


def get_annonces_by_user(user_id: int) -> list[dict]:
    """Retourne les annonces publiées par un utilisateur donné."""
    rs = _execute(
        """
        SELECT *
        FROM annonces
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        [user_id],
    )
    return _rows_to_dicts(rs)


def get_user_by_email(email: str) -> dict | None:
    """Cherche un utilisateur dans la base grâce à son email."""
    rs = _execute(
        "SELECT * FROM users WHERE email = ?",
        [email],
    )
    return _row_to_dict(rs)


def get_user_by_id(user_id: int) -> dict | None:
    rs = _execute(
        "SELECT * FROM users WHERE id = ?",
        [user_id],
    )
    return _row_to_dict(rs)


def get_public_user_by_id(user_id: int) -> dict | None:
    rs = _execute(
        "SELECT id, name, created_at FROM users WHERE id = ?",
        [user_id],
    )
    return _row_to_dict(rs)


def update_user(user_id: int, name: str, email: str) -> bool:
    rs = _execute(
        "UPDATE users SET name = ?, email = ? WHERE id = ?",
        [name, email, user_id],
    )
    return (rs.rows_affected or 0) > 0


def insert_user(name: str, email: str, password_hash: str) -> int:
    """Ajoute un nouvel utilisateur dans `users` et retourne son ID."""
    rs = _execute(
        """
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
        RETURNING id
        """,
        [name, email, password_hash],
    )
    row = _row_to_dict(rs)
    if row and "id" in row:
        return int(row["id"])
    return int(rs.last_insert_rowid or 0)


def update_annonce(
    annonce_id: int,
    user_id: int,
    title: str,
    city: str,
    price: int,
    description: str,
    image_filename: str = None,
) -> bool:
    """Modifie une annonce existante si elle appartient à `user_id`."""
    if image_filename:
        rs = _execute(
            """
            UPDATE annonces
            SET title = ?, city = ?, price = ?, description = ?, image_filename = ?
            WHERE id = ? AND user_id = ?
            """,
            [title, city, price, description, image_filename, annonce_id, user_id],
        )
    else:
        rs = _execute(
            """
            UPDATE annonces
            SET title = ?, city = ?, price = ?, description = ?
            WHERE id = ? AND user_id = ?
            """,
            [title, city, price, description, annonce_id, user_id],
        )
    return (rs.rows_affected or 0) > 0

def update_annonce_sold(annonce_id: int, user_id: int, is_sold: int) -> bool:
    """Met à jour le statut `is_sold` (0 ou 1) d'une annonce si elle appartient à `user_id`."""
    rs = _execute(
        """
        UPDATE annonces
        SET is_sold = ?
        WHERE id = ? AND user_id = ?
        """,
        [is_sold, annonce_id, user_id],
    )
    return (rs.rows_affected or 0) > 0