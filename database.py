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
    conn = get_db_connection()  # Ouvre la connexion à database.db
    cursor = conn.cursor()      # Crée un curseur pour exécuter du SQL
    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)            # Le '?' protège contre les failles de sécurité (injections SQL)
        )
        return cursor.fetchone()  # Récupère le premier résultat trouvé (ou None)
    finally:
        conn.close()            # Ferme toujours la connexion, même en cas d'erreur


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
        conn.commit()             # Obligatoire pour sauvegarder définitivement l'ajout
        return cursor.lastrowid   # Renvoie l'ID du nouvel utilisateur créé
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
        # rowcount > 0 vérifie qu'une ligne a bien été modifiée (donc que l'annonce existait et appartenait bien à user_id)
        return cursor.rowcount > 0
    finally:
        conn.close()
