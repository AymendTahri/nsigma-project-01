# Contrat Front / Back — lebonimag

Ce document décrit l'interface actuelle entre les templates Jinja2, les routes Flask et Turso/libSQL.

## 1. Base de données

L'accès se fait via `database.py` avec `libsql-client`. Les requêtes doivent utiliser des paramètres `?`; ne jamais construire une requête SQL avec des valeurs issues d'un formulaire.

### Table `users`

| Colonne | Type | Contraintes |
| --- | --- | --- |
| `id` | `INTEGER` | Clé primaire |
| `name` | `TEXT` | Requis |
| `email` | `TEXT` | Unique, requis |
| `password_hash` | `TEXT` | Requis, jamais exposé aux templates |
| `created_at` | `DATETIME` | Valeur par défaut |

### Table `annonces`

| Colonne | Type | Contraintes |
| --- | --- | --- |
| `id` | `INTEGER` | Clé primaire |
| `user_id` | `INTEGER` | Requis, clé étrangère vers `users.id` |
| `title` | `TEXT` | Requis |
| `city` | `TEXT` | Requis |
| `price` | `INTEGER` | Requis, doit être `>= 0` |
| `description` | `TEXT` | Requis |
| `image_filename` | `TEXT` | URL Cloudinary ou valeur locale; défaut `default.jpg` |
| `is_sold` | `INTEGER` | `0` disponible, `1` vendu |
| `created_at` | `DATETIME` | Valeur par défaut |

## 2. Objet `annonce`

Chaque annonce récupérée peut contenir :

```python
{
    "id": 1,
    "user_id": 4,
    "title": "Calculatrice",
    "city": "Grenoble",
    "price": 40,
    "description": "Calculatrice en bon état",
    "image_filename": "https://...",
    "is_sold": 0,
    "created_at": "2026-12-02 12:00:00",
    "author_name": "Utilisateur",
    "author_email": "utilisateur@example.com",
}
```

`author_name` et `author_email` sont présents lors des jointures avec `users`. Ils ne doivent pas être envoyés comme données sensibles à une autre origine.

## 3. Objets Jinja disponibles

| Objet / variable | Disponible sur | Format |
| --- | --- | --- |
| `annonces` | `/`, `/mes_annonces` | `list[dict]` |
| `annonce` | `/annonce/<id>`, `/annonce/<id>/modifier` | `dict` |
| `user` | `/profil` | `dict` |
| `session["user_id"]` | Toutes les templates | `int \| absent` |
| `session["user_name"]` | Après connexion | `str \| absent` |
| `nb_total`, `nb_disponibles`, `nb_vendues` | `/mes_annonces`, `/profil` | `int` |

## 4. Routes actuelles

### Accueil et recherche

**GET `/`**

Paramètres optionnels :

| Paramètre | Type | Valeur |
| --- | --- | --- |
| `q` | `str` | Texte recherché dans titre et description |
| `city` | `str` | Ville ou sous-chaîne de ville |
| `min_price` | `int` | Prix minimum |
| `max_price` | `int` | Prix maximum |
| `sort` | `str` | `0` récent, `1` prix croissant, `2` prix décroissant |
| `available_only` | `str` | `1` pour masquer les annonces vendues |

Retourne `index.html` avec `annonces`.

### Inscription

**GET/POST `/inscription`**

POST attend :

```text
name
email
password
password_confirmation
```

Le mot de passe doit avoir au moins 4 caractères. Le mot de passe de confirmation doit être identique. Un mot de passe est toujours haché par `werkzeug.security.generate_password_hash`.

Succès : redirection vers `/connexion`. Échec : template avec message flash `error`.

### Connexion

**GET/POST `/connexion`**

POST attend `email` et `password`.

Succès : ajout de `user_id` et `user_name` dans la session, puis redirection vers `/`.

Échec : template avec message flash sans révéler si l'email existe.

### Déconnexion

**POST `/deconnexion`**

Vide la session puis redirige vers `/`.

### Créer une annonce

**GET/POST `/ajouter`**

Aliases acceptés : `/annonces/nouvelle`.

POST utilise `multipart/form-data` :

```text
title
city
price
description
image
```

`title`, `city`, `description` sont obligatoires. `price` doit être un entier positif ou nul.

`image` peut être absent : dans ce cas `default.jpg` est utilisé. Si présent, Cloudinary doit être configuré et l'image doit être JPEG, PNG, WebP ou GIF, avec une taille maximale de 10 Mo.

La route exige `session["user_id"]`.

### Liste des annonces utilisateur

**GET `/mes_annonces`**

Paramètres optionnels :

| Paramètre | Valeurs |
| --- | --- |
| `status` | `all`, `available`, `sold` |
| `q` | Texte recherché dans ses annonces |

La route exige une session utilisateur.

### Détail

**GET `/annonce/<annonce_id>`**

Retourne `detail.html` avec `annonce`. Si l'annonce n'existe pas, redirection vers `/`.

### Modifier une annonce

**GET/POST `/annonce/<annonce_id>/modifier`**

POST attend :

```text
title
city
price
description
image optionnel
is_sold optionnel
```

Seul le propriétaire peut modifier l'annonce. `is_sold=1`, `true`, `on` ou coché signifie vendu; sinon disponible.

### Supprimer une annonce

**POST `/annonce/<annonce_id>/supprimer`**

Aliases acceptés : `/annonces/<annonce_id>/supprimer`.

Seul le propriétaire peut supprimer l'annonce.

### Basculer le statut vendu

**POST `/annonce/<annonce_id>/vendu`**

Alias accepté : `/annonce/<annonce_id>/toggle-sold`.

Inverser le statut lorsqu'aucun champ `is_sold` n'est envoyé. Si `is_sold` est envoyé, la valeur demandée est appliquée.

### Profil

**GET/POST `/profil`**

POST attend `name` et `email`. L'utilisateur doit être connecté.

Succès : mise à jour et redirection vers `/profil`. L'email doit rester unique.

### Santé de la base

**GET `/health/db`**

Réponse JSON réussie :

```json
{"status": "ok", "tables": ["users", "annonces"]}
```

Réponse en cas d'échec :

```json
{"status": "error", "detail": "..."}
```

## 5. Sécurité et contrats attendus

- Les opérations sensibles exigent une session Flask.
- Les modifications et suppressions vérifient `annonce.user_id == session["user_id"]`.
- Les routes mutantes doivent utiliser `POST`.
- Les mots de passe ne sont jamais retournés.
- Tous les identifiants sont lus depuis `.env` ou les variables d'environnement.
- `.env` ne doit jamais être versionné.
- Les erreurs utilisateur sont affichées avec `flash(message, "error")`.
- Les succès peuvent utiliser `flash(message, "success")`.

## 6. Fonctions principales

### `crud.py`

| Fonction | Rôle |
| --- | --- |
| `create_user` | Valide et crée un utilisateur |
| `authenticate_user` | Vérifie email et mot de passe |
| `get_user` | Récupère un utilisateur |
| `update_user` | Met à jour nom et email |
| `create_annonce` | Valide et crée une annonce |
| `update_annonce` | Met à jour une annonce |
| `delete_annonce` | Supprime une annonce possédée |
| `set_annonce_sold` | Définit le statut vendu |
| `filter_annonces` | Applique recherche, filtres et tri |
| `get_user_annonces` | Liste les annonces d'un utilisateur |

### `database.py`

| Fonction | Rôle |
| --- | --- |
| `insert_user` / `get_user_by_email` | Utilisateurs |
| `insert_annonce` / `update_annonce` | Annonces |
| `remove_annonce` | Suppression par annonce et propriétaire |
| `get_annonce_by_id` | Détail avec auteur |
| `list_annonces` | Liste complète avec auteur |
| `get_annonces_by_user` | Annonces d'un utilisateur |
| `update_annonce_sold` | Statut vendu |
