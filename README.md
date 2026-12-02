# lebonimag

Application Flask de petites annonces pour les étudiants du campus de Grenoble.

## Technologies

- Python 3.11+ et Flask
- Turso / libSQL
- Cloudinary pour les photos
- Jinja2 et Tailwind CSS

## Prérequis

- Python 3.11 ou supérieur
- Git
- Un accès Turso pour le développeur qui partage une base de données
- Un compte Cloudinary si les uploads d'images doivent être testés

## Installation

### 1. Cloner le dépôt

```powershell
git clone https://github.com/AymendTahri/nsigma-project-01.git
cd nsigma-project-01
```

Sous Linux ou macOS, remplacez les commandes d'environnement virtuel indiquées ci-dessous par la syntaxe adaptée.

### 2. Créer l'environnement virtuel

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloque l'exécution du script :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Installer les dépendances

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Le fichier `requirements.txt` contient les dépendances Python nécessaires au projet :

```text
Flask==3.1.3
libsql-client==0.3.1
python-dotenv==1.2.4
Werkzeug==3.1.3
```

## Configuration de `.env`

Copiez le modèle :

```powershell
Copy-Item .env.example .env
```

Puis demandez les variables réelles au responsable du projet. Le fichier `.env` ne doit jamais être publié sur Git.

```dotenv
TURSO_DATABASE_URL=libsql://nom-de-la-base.turso.io
TURSO_AUTH_TOKEN=token-turso
SECRET_KEY=une-cle-aleatoire-longue
FLASK_DEBUG=0
CLOUDINARY_CLOUD_NAME=nom-cloudinary
CLOUDINARY_API_KEY=cled-api
CLOUDINARY_API_SECRET=secret-api
CLOUDINARY_FOLDER=lebonimag
```

Description des variables :

| Variable | Obligatoire | Utilisation |
| --- | --- | --- |
| `TURSO_DATABASE_URL` | Oui | URL HTTPS ou `libsql://` de la base Turso |
| `TURSO_AUTH_TOKEN` | Oui | Jeton d'accès Turso |
| `SECRET_KEY` | Fortement recommandé | Signature des sessions Flask |
| `FLASK_DEBUG` | Non | Mettre `1` uniquement en développement |
| `CLOUDINARY_CLOUD_NAME` | Pour les uploads | Nom du Cloud cloudinary |
| `CLOUDINARY_API_KEY` | Pour les uploads | Clé API Cloudinary |
| `CLOUDINARY_API_SECRET` | Pour les uploads | Secret API Cloudinary |
| `CLOUDINARY_FOLDER` | Non | Dossier Cloudinary, `lebonimag` par défaut |

Générez une clé Flask locale avec :

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Utilisez une clé différente sur chaque environnement.

### Sécurité des identifiants

- Ne jamais partager un `.env` dans le chat, une capture d'écran ou une Pull Request.
- Ne jamais ajouter `.env` à Git.
- Si un token est publié accidentellement, il faut le révoquer et en créer un nouveau immédiatement.
- Chaque développeur peut utiliser sa propre base ou ses propres identifiants Cloudinary.

## Initialiser la base Turso

La base doit contenir les tables définies dans `init_db.sql`.

Depuis le projet, avec les variables `.env` correctement configurées :

```powershell
python -c "from database import init_schema_from_sql; init_schema_from_sql(); print('Schema initialise')"
```

Cette commande utilise aussi les variables réelles de votre `.env`. Après l'initialisation, vérifiez la connexion :

```text
http://127.0.0.1:5000/health/db
```

## Lancer l'application

```powershell
python app.py
```

L'application est disponible sur `http://127.0.0.1:5000`.

Pour activer le mode debug uniquement en local :

```dotenv
FLASK_DEBUG=1
```

Ne jamais activer le debug en production.

## Structure utile

```text
app.py             Routes Flask et gestion des sessions
crud.py            Validation métier et logique applicative
database.py        Accès Turso/libSQL
storage.py         Upload des images vers Cloudinary
init_db.sql        Schéma des utilisateurs et annonces
templates/         Templates Jinja2
static/            Ressources publiques
.env.example       Modèle des variables locales
requirements.txt   Dépendances Python
```

## Fonctionnalités

- Consultation des annonces avec recherche, filtres et tri
- Inscription, connexion et déconnexion
- Création, modification et suppression d'annonces
- Restrictions d'accès sur les annonces appartenant à l'utilisateur
- Statut disponible / vendu
- Profil utilisateur et pages publiques des vendeurs
- Upload Cloudinary facultatif avec validation du type et de la taille des images

## Vérification rapide

Avant de pousser une modification :

```powershell
python -m compileall -q app.py crud.py database.py storage.py
python -c "import app; print(app.app.url_map)"
```

Puis testez dans le navigateur :

- `GET /`
- `GET /inscription`
- `GET /connexion`
- `POST /ajouter` avec une session connectée
- Modification et suppression d'une annonce appartenant au compte testé
- `GET /health/db`

## Workflow Git

Ne développez pas directement sur `main` :

```powershell
git checkout main
git pull origin main
git checkout -b feat/ma-fonctionnalite
```

Avant la Pull Request :

```powershell
git add .
git diff --cached
git commit -m "feat: description courte"
git push -u origin feat/ma-fonctionnalite
```

Vérifiez qu'aucun fichier `.env`, `.venv` ou `__pycache__` n'est inclus.
