# 🤖 Robo-Advisor API

API REST simulant un service de Robo-Advisor pour la gestion de portefeuilles d'investissement.  
Construite avec **FastAPI · PostgreSQL · SQLAlchemy · Docker**.

---

## 🗂 Structure du projet

```
robo-advisor/
├── app/
│   ├── main.py                        # Point d'entrée FastAPI
│   ├── core/
│   │   ├── config.py                  # Settings Pydantic (env vars)
│   │   └── security.py                # JWT, bcrypt
│   ├── db/
│   │   └── session.py                 # Engine SQLAlchemy + get_db()
│   ├── models/
│   │   └── models.py                  # ORM : Client, InvestorProfile, Portfolio…
│   ├── schemas/
│   │   └── schemas.py                 # Schémas Pydantic (I/O)
│   ├── services/
│   │   ├── client_service.py          # CRUD clients
│   │   ├── risk_service.py            # Score, profil, allocations
│   │   ├── portfolio_service.py       # CRUD portefeuilles
│   │   └── simulation_service.py      # Simulation de rendement
│   └── api/v1/
│       ├── deps.py                    # Dépendance get_current_client
│       ├── router.py                  # Agrégation des routers
│       └── endpoints/
│           ├── auth.py                # /auth/register  /auth/login
│           ├── clients.py             # /clients/me
│           ├── profiles.py            # /profiles/  /profiles/recommendation
│           ├── portfolios.py          # /portfolios/
│           └── simulations.py         # /portfolios/{id}/simulations
├── alembic/                           # Migrations DB
│   ├── env.py
│   └── versions/0001_initial.py
├── tests/
│   └── test_api.py                    # Tests unitaires + intégration
├── scripts/
│   └── init.sql                       # SQL exécuté au premier démarrage Docker
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── alembic.ini
└── .env.example
```

---

## 🚀 Démarrage rapide

### Prérequis
- Docker & Docker Compose

### Lancer l'API

```bash
# 1. Copier les variables d'environnement
cp .env.example .env

# 2. Démarrer les services
docker compose up --build

# 3. L'API est disponible sur
#    http://localhost:8000/docs   ← Swagger UI
#    http://localhost:8000/redoc  ← ReDoc
```

---

## 📋 Variables d'environnement

| Variable | Défaut | Description |
|---|---|---|
| `POSTGRES_USER` | `robo_user` | Utilisateur PostgreSQL |
| `POSTGRES_PASSWORD` | `robo_pass` | Mot de passe PostgreSQL |
| `POSTGRES_DB` | `robo_advisor` | Nom de la base |
| `SECRET_KEY` | *(à changer)* | Clé de signature JWT |
| `ENVIRONMENT` | `development` | Environnement d'exécution |

---

## 🔌 Endpoints

### Authentification
| Méthode | Route | Description |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Créer un compte client |
| `POST` | `/api/v1/auth/login` | Obtenir un token JWT |

### Client
| Méthode | Route | Description |
|---|---|---|
| `GET` | `/api/v1/clients/me` | Voir son profil |
| `PATCH` | `/api/v1/clients/me` | Modifier son profil |
| `DELETE` | `/api/v1/clients/me` | Désactiver son compte |

### Profil investisseur
| Méthode | Route | Description |
|---|---|---|
| `POST` | `/api/v1/profiles/` | Soumettre le questionnaire de risque |
| `GET` | `/api/v1/profiles/` | Voir son profil de risque |
| `GET` | `/api/v1/profiles/recommendation` | Obtenir l'allocation recommandée |

### Portefeuilles
| Méthode | Route | Description |
|---|---|---|
| `POST` | `/api/v1/portfolios/` | Créer un portefeuille |
| `GET` | `/api/v1/portfolios/` | Lister ses portefeuilles |
| `GET` | `/api/v1/portfolios/{id}` | Détail d'un portefeuille |
| `DELETE` | `/api/v1/portfolios/{id}` | Archiver un portefeuille |

### Simulations
| Méthode | Route | Description |
|---|---|---|
| `POST` | `/api/v1/portfolios/{id}/simulations` | Lancer une simulation |
| `GET` | `/api/v1/portfolios/{id}/simulations` | Historique des simulations |

---

## 🎯 Profils de risque

Le score (0–100) est calculé depuis le questionnaire et détermine le profil :

| Score | Profil | Allocation dominante |
|---|---|---|
| 0–19 | Conservateur | 50% Obligations, 25% Cash |
| 20–39 | Modéré | 40% Obligations, 25% Actions |
| 40–59 | Équilibré | 40% Actions, 30% Obligations |
| 60–79 | Dynamique | 60% Actions, 15% Immobilier |
| 80–100 | Agressif | 70% Actions, 15% Crypto |

---

## 📈 Simulation de rendement

La simulation produit 3 scénarios via capitalisation composée avec versements mensuels :

- **Pessimiste** : taux de base − 4%
- **Réaliste** : taux de base (rendement pondéré du portefeuille)
- **Optimiste** : taux de base + 4%

---

## 🧪 Tests

```bash
# Depuis le conteneur ou avec Python local
pip install -r requirements.txt
pytest tests/ -v
```

---

## 🗄 Migrations Alembic

```bash
# Générer une nouvelle migration
alembic revision --autogenerate -m "description"

# Appliquer les migrations
alembic upgrade head

# Revenir en arrière
alembic downgrade -1
```

---

## 🔒 Sécurité

- Mots de passe hashés avec **bcrypt** (passlib)
- Authentification via **JWT** (python-jose)
- Tokens Bearer, expiration configurable (défaut : 24h)
- Isolation totale des données par client (chaque requête vérifie `client_id`)
