import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")


def get_db_connection():
    """Ouvre une connexion SQLite avec support des clés étrangères et accès par nom de colonne."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def insert_annonce(user_id: int, title: str, city: str, price: int, description: str, image_filename: str) -> int:
    """Exécute l'insertion SQL dans la table `annonces` et retourne l'ID créé."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO annonces (user_id, title, city, price, description, image_filename)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, title, city, price, description, image_filename)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def remove_annonce(annonce_id: int, user_id: int) -> bool:
    """Supprime l'annonce en base uniquement si elle appartient à `user_id`."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            DELETE FROM annonces
            WHERE id = ? AND user_id = ?
            """,
            (annonce_id, user_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def get_user_by_email(email: str):
    """
    Rôle : Chercher un utilisateur dans la base grâce à son email.
    Retourne : La ligne de l'utilisateur s'il existe, ou None s'il n'existe pas.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        )
        return cursor.fetchone()
    finally:
        conn.close()


def insert_user(name: str, email: str, password_hash: str) -> int:
    """
    Rôle : Ajouter un nouvel utilisateur dans la table 'users'.
    Retourne : Le numéro (id) généré automatiquement pour ce nouvel inscrit.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, password_hash)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_annonce_by_id(annonce_id: int):
    """
    Rôle : Récupérer une annonce précise par son ID (pour pré-remplir le formulaire de modification).
    Retourne : La ligne de l'annonce si elle existe, ou None sinon.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM annonces WHERE id = ?", (annonce_id,))
        return cursor.fetchone()
    finally:
        conn.close()


def update_annonce(annonce_id: int, user_id: int, title: str, city: str, price: int, description: str, image_filename: str = None) -> bool:
    """
    Rôle : Modifier les informations d'une annonce existante.
    Retourne : True si l'annonce a bien été modifiée, False sinon.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if image_filename:
            # Cas 1 : L'utilisateur a envoyé une nouvelle photo -> on met aussi à jour image_filename
            cursor.execute(
                """
                UPDATE annonces
                SET title = ?, city = ?, price = ?, description = ?, image_filename = ?
                WHERE id = ? AND user_id = ?
                """,
                (title, city, price, description, image_filename, annonce_id, user_id)
            )
        else:
            # Cas 2 : Pas de nouvelle photo -> on garde l'ancienne image en base
            cursor.execute(
                """
                UPDATE annonces
                SET title = ?, city = ?, price = ?, description = ?
                WHERE id = ? AND user_id = ?
                """,
                (title, city, price, description, annonce_id, user_id)
            )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def fetch_filtered_annonces(
    title: str | None = None,
    city: str | None = None,
    prix_min: int | None = None,
    prix_max: int | None = None,
    order: int = 0
) -> list:
    """
    Rôle : Récupérer les annonces depuis la base en appliquant les filtres et le tri choisis.
    Retourne : Une liste de lignes SQLite contenant chaque annonce et le nom de son vendeur.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 1. Requête de base :
        # - JOIN users permet de récupérer le nom du vendeur (author_name) en plus des infos de l'annonce.
        # - WHERE 1=1 est toujours vrai : cela permet d'ajouter facilement des "AND ..."
        #   à la suite selon les filtres actifs, sans se soucier de savoir lequel est le premier.
        query = """
            SELECT annonces.*, users.name AS author_name
            FROM annonces
            JOIN users ON annonces.user_id = users.id
            WHERE 1=1
        """
        # Liste qui stocke les valeurs des filtres dans l'ordre des '?' (protège contre les injections SQL)
        params = []

        # 2. Ajout dynamique des filtres s'ils ont été renseignés :
        if title:
            # LIKE avec '%...%' cherche le mot-clé n'importe où dans le titre
            query += " AND annonces.title LIKE ?"
            params.append(f"%{title}%")

        if city:
            query += " AND annonces.city LIKE ?"
            params.append(f"%{city}%")

        if prix_min is not None:
            query += " AND annonces.price >= ?"
            params.append(prix_min)

        if prix_max is not None:
            query += " AND annonces.price <= ?"
            params.append(prix_max)

        # 3. Tri des résultats selon la valeur de 'order' :
        if order == 1:
            query += " ORDER BY annonces.price ASC"          # 1 = prix croissant
        elif order == 2:
            query += " ORDER BY annonces.price DESC"         # 2 = prix décroissant
        else:
            # 0 (par défaut) = plus récent en premier (id DESC départage deux annonces créées à la même seconde)
            query += " ORDER BY annonces.created_at DESC, annonces.id DESC"

        # 4. Exécution finale et renvoi de toutes les lignes trouvées
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        conn.close()
