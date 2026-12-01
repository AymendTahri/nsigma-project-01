-- Active la vérification des liens entre les tables 
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS annonces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    city TEXT NOT NULL,
    price INTEGER NOT NULL,
    description TEXT NOT NULL,
    image_filename TEXT DEFAULT 'default.jpg',
    is_sold INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    -- Si un utilisateur supprime son compte, toutes ses annonces sont supprimées automatiquement
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
