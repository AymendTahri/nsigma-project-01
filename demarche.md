# Démarche de projet — lebonimag

Ce document retrace l'organisation de l'équipe, la méthodologie mise en place ainsi que l'avancement quotidien du projet **lebonimag** (application web de petites annonces en Python/Flask, Turso/LibSQL et HTML/Tailwind CSS).

## 1. Équipe et répartition des rôles

Afin de tirer parti des compétences de chacun et d'avancer efficacement, l'équipe s'est organisée en deux pôles :

- **Pôle Front-end (Interfaces & Architecture)** : **Rayan** & **Ilias**
  - Conception des maquettes et des pages HTML (Tailwind CSS)
  - Architecture globale du projet, intégration des templates Flask et gestion du stockage des médias

- **Pôle Back-end (Base de données & Logique métier)** : **Idir** & **Eymen**
  - Création et gestion de la base de données SQLite / Turso (`init_db.sql`, `database.py`)
  - Implémentation des fonctionnalités métier, des filtres et du CRUD (`crud.py`, routes Flask)

## 2. Méthodologie de travail et workflow Git

### Organisation agile

- **Points quotidiens (Daily)** : un appel chaque jour pour faire le point sur l'avancement, débloquer les problèmes techniques et mettre à jour le **backlog**.

### Workflow Git collaboratif (Feature Branch + Validation)

Pour garantir la stabilité de la branche principale `main` et éviter les conflits ou régressions :

- **1 fonctionnalité = 1 branche dédiée** : chaque développement se fait sur une branche séparée depuis `main` (ex. `feature/bdd-init`, `feature/page-accueil`, `feature/crud-annonces`).
- **Validation obligatoire avant chaque merge** : aucune modification n'est fusionnée directement sur `main`. Chaque branche passe par une **Pull Request** relue et validée par au moins un autre membre de l'équipe avant le merge (sans *fast-forward*, `--no-ff`, afin de conserver un historique clair).

## 3. Journal de bord (Avancement)

### Dimanche — Prise de contact

- Premier échange entre les membres du groupe (Rayan, Ilias, Eymen, Idir).
- Lancement de la dynamique d'équipe et planification de la première réunion de cadrage.

### Lundi — Cadrage, choix techniques et répartition

- **Premier appel d'équipe** :
  - Définition de la **méthode de travail agile** : mise en place d'un appel quotidien pour suivre le backlog et synchroniser l'avancement de chacun.
  - **Tour de table des compétences** : évaluation des forces et connaissances techniques de chaque membre afin de répartir les tâches de manière cohérente.
  - **Définition du périmètre fonctionnel** : sélection des fonctionnalités à implémenter (liste et filtrage des annonces, détail, ajout/modification/suppression, gestion du statut vendu `is_sold`, espace utilisateur et profil).
  - **Veille et choix des technologies** : validation de la stack technique (**Python / Flask**, **SQLite**, **HTML / Tailwind CSS**).
  - **Répartition officielle des pôles** : Front-end confié à **Rayan** et **Ilias** ; Back-end confié à **Idir** et **Eymen**.
  - **Prise en main de Git** : installation, configuration et mise en place du workflow Git (1 feature = 1 branche, validation avant merge).

### Mardi — Initialisation technique et découpage du travail

- **Second appel d'équipe** :
  - Finalisation de la prise en main des outils (environnement virtuel `.venv`, branches Git, Pull Requests sur GitHub).
  - Validation précise du travail de chacun pour les prochains jours et **découpage du travail à venir** dans le backlog.
- **Premières réalisations techniques** :
  - **Idir** : création du schéma de la base de données SQLite (`users` et `annonces`).
  - **Rayan** : mise en place de l'architecture complète du dépôt GitHub, du squelette de l'application (`app.py`, `templates/base.html`, `templates/index.html`, `requirements.txt`, `.gitignore`) ainsi que de la documentation (`README.md`, `ARCHITECTURE_DB.md`, `demarche.md`).

### Vendredi — Développement Back-end (CRUD) et Maquettes Front-end

- **Eymen** : implémentation de la connexion SQLite (`database.py`), des fonctions de création et de suppression d'annonces (`crud.py`) et des routes associées dans `app.py`.
- **Rayan** : conception de la maquette UI (`Maquette – Site de petites annonces lebonimag.pdf`) et réalisation des templates HTML/Tailwind (`_card.html`, `ajouter.html`, `connexion.html`, `detail.html`, `inscription.html`, `modifier.html`, `profil.html`).

### Dimanche — Compléments Front-end et finalisation de l'interface

- **Ilias** :
  - Création de la page `templates/mes_annonces.html` (onglets de filtrage en direct, recherche instantanée, bascule du statut vendu, modale de confirmation de suppression et balises Jinja prêtes pour l'intégration back-end) et ajout de la route `/mes-annonces` dans `app.py`.
  - Mise en place du dossier `static/uploads/` (`default.jpg` et `exemple1.jpg`) pour le rendu des photos et l'image par défaut.
  - Amélioration de `templates/base.html` : prise en charge des messages flash (`get_flashed_messages`), ajout du lien « Mes annonces », du bouton de déconnexion et du pied de page (`footer`).

### Lundi & Mardi — Finalisation du Back-end, filtres et migration cloud (Turso)

- **Appel d'équipe (Daily)** :
  - Point sur l'avancement du back-end, des filtres et de la synchronisation des données locales entre les membres de l'équipe.
  - Décision de centraliser la base de données et l'hébergement des photos pour faciliter les tests communs.
- **Réalisations techniques** :
  - **Idir & Eymen (Pôle Back-end)** : finalisation des fonctions du CRUD (`crud.py`), implémentation des filtres de recherche et de tri côté back-end, ainsi que de la gestion de l'authentification et des sessions utilisateurs (inscription, connexion, déconnexion).
  - **Rayan** :
    - Migration de la base SQLite locale vers **Turso (LibSQL)** (`database.py`, configuration `.env` et `requirements.txt`) afin de partager une base commune à toute l'équipe.
    - Ajout d'une route de diagnostic `/health/db` pour vérifier la connexion à Turso et la présence des tables (`users`, `annonces`).
    - Séparation stricte des responsabilités entre `database.py` (requêtes SQL), `crud.py` (validation métier) et `app.py` (couche HTTP et routage).

### Mercredi — Intégration complète des routes, statut vendu et stockage photo Cloudinary

- **Réalisations techniques** :
  - **Idir & Eymen (Pôle Back-end)** : finalisation des derniers raccordements entre les filtres back-end, le CRUD complet et les routes de connexion/gestion de compte.
  - **Rayan** :
    - Implémentation de la gestion du statut vendu (`is_sold`) dans `database.py`, `crud.py` et via la route dédiée dans `app.py`.
    - Raccordement complet des routes Flask (`index`, `inscription`, `connexion`, `deconnexion`, `detail_annonce`, `modifier_annonce`, `mes_annonces`, `profil`) aux fonctions du CRUD.
    - Configuration d'un environnement **Cloudinary** et création d'un module dédié `storage.py` pour héberger les photos d'annonces dans le cloud (`CLOUDINARY_FOLDER=lebonimag`) et partager les visuels entre tous les membres de l'équipe.
- **Appel d'équipe (Daily du soir)** :
  - Démonstration de la connexion Turso + Cloudinary, vérification des filtres et du flux utilisateur complet avant livraison.