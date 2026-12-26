# Newsletter de l'Institut National du Numérique et d'Intelligence Artificielle (INNIA)

Application web de newsletter développée avec **Flask (Python 3.12)** et une base de données **PostgreSQL 16**, entièrement déployée avec **Docker Compose**. Elle permet de consulter les articles publiés, d'en publier de nouveaux et de s'abonner par email, tout en illustrant la gestion des services, l'isolation réseau et la persistance des données.

## Prérequis

- **Docker** et **Docker Compose** (ou **Docker Desktop** sous Windows/macOS)
- Un navigateur web

## Structure du projet

```text
newsletter/
├── compose.yaml            # Définition des services, réseaux et volume
├── .env                    # Variables d'environnement (identifiants PostgreSQL)
├── db/
│   └── init.sql            # Création des tables et insertion des 2 articles d'exemple
├── web/
│   ├── app.py              # Application Flask (routes /, /publish, /subscribe)
│   ├── requirements.txt    # Dépendances Python (Flask, psycopg2-binary)
│   ├── Dockerfile          # Construction de l'image web (python:3.12-slim)
│   ├── templates/
│   │   ├── index.html      # Page d'accueil (articles et formulaire d'abonnement)
│   │   └── publish.html    # Formulaire de publication d'un article
│   └── static/
│       └── style.css       # Feuille de style du site
└── screenshots/            # Captures d'écran des tests et du résultat
```

## Démarrer le projet

Depuis le dossier `newsletter/`, construire l'image et démarrer les conteneurs en arrière-plan :

```bash
docker compose up -d --build
```

Vérifier que les deux conteneurs fonctionnent et que `db` est à l'état `healthy` :

```bash
docker compose ps
```

Ouvrir ensuite dans le navigateur :

- **Page d'accueil :** http://localhost:5000
- **Publier un article :** http://localhost:5000/publish

## Architecture

- **Service `web`** : application Flask construite depuis `web/Dockerfile`, exposée sur le port `5000` et connectée aux réseaux `frontend` et `backend`. Elle attend que `db` soit `healthy` (`depends_on` + `service_healthy`) avant de démarrer, et se connecte à la base via le nom de service `db`.
- **Service `db`** : base de données **PostgreSQL 16** initialisée automatiquement au premier démarrage par `db/init.sql` (tables `articles` et `subscribers`, plus deux articles d'exemple). Elle est reliée uniquement au réseau `backend`, n'expose aucun port sur la machine hôte, et vérifie sa disponibilité via `pg_isready`.
- **Réseaux** :
  - `frontend` : contient uniquement `web`.
  - `backend` (`internal: true`) : réseau isolé de l'extérieur réunissant `web` et `db` pour sécuriser la base de données.
- **Volume `db_data`** : monté sur `/var/lib/postgresql/data` afin de stocker les fichiers de la base en dehors du conteneur et d'assurer leur persistance.

## Vérifier la persistance

1. Sur http://localhost:5000/publish, publier un article (par exemple `Test de persistance`) et, sur http://localhost:5000, s'abonner avec `test@example.com`.
2. Relever les identifiants des conteneurs actuels :
   ```bash
   docker compose ps -q
   ```
3. Supprimer les conteneurs (tout en conservant le volume) puis les recréer :
   ```bash
   docker compose down
   docker compose up -d
   ```
4. Vérifier que les identifiants des conteneurs ont changé (`docker compose ps -q`), puis contrôler que les données sont toujours présentes sur http://localhost:5000 ou directement dans PostgreSQL :
   ```bash
   docker compose exec db psql -U app -d newsletter -c "SELECT * FROM articles;"
   docker compose exec db psql -U app -d newsletter -c "SELECT * FROM subscribers;"
   ```

## Vérifier l'isolation réseau

- `web` parvient à résoudre le nom `db` (ils partagent le réseau `backend`) :
  ```bash
  docker compose exec web python -c "import socket; print(socket.gethostbyname('db'))"
  ```
- Un conteneur temporaire placé uniquement sur `frontend` ne peut pas résoudre `db` (la commande échoue, ce qui prouve l'isolation) :
  ```bash
  docker run --rm --network newsletter_frontend busybox nslookup db
  ```

## Arrêter le projet

- **Conserver les données :**
  ```bash
  docker compose down
  ```
  Arrête et supprime les conteneurs et les réseaux, tout en gardant le volume `db_data`.
- **Supprimer aussi les données :**
  ```bash
  docker compose down -v
  ```
  Supprime les conteneurs, les réseaux **et** le volume `db_data`. Au prochain démarrage, le volume étant vide, PostgreSQL réexécute `db/init.sql` et seuls les deux articles d'exemple réapparaissent.

## Équipe

- **Youssef CHAFIK** — Base de données, Docker Compose et application Flask
- **Houssam BENCHAILA** — Pages web et design
- **Othman BADI** — Tests et README
- **Oussama ZAYANE** — Rapport final

