# Partner Content Ingestion - Free TV

## 📋 Vue d'ensemble du projet

**Partner Content Ingestion** est un service backend professionnel conçu pour ingérer, valider et stocker un catalogue de contenu TV provenant de partenaires externes. Le projet utilise **TVMaze API** comme source de données simulant un vrai partenaire TV.

### Contexte métier
Free TV intègre un nouveau partenaire TV (**TVMaze**) qui fournit un catalogue de séries TV. Le backend doit :
- ✅ Ingérer le catalogue de façon asynchrone
- ✅ Valider les données avec rigueur (Pydantic)
- ✅ Éviter les doublons via Redis
- ✅ Stocker en PostgreSQL avec optimisations
- ✅ Exposer une API REST pour consultation
- ✅ Être robuste, scalable et dockerisé

---

## 🏗️ Architecture

```
┌─────────────────────┐
│   TVMaze API        │
│ (https://api.      │
│  tvmaze.com/shows)  │
└──────────┬──────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Django Ingestion Service        │
│  • Fetcher (API)                 │
│  • Validator (Pydantic)          │
│  • Mapper (Domain Logic)         │
│  • Duplicate Detection (Redis)   │
│  • Bulk Insert (PostgreSQL)      │
└──────────┬───────────────────────┘
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
┌─────────────┐ ┌────────────────┐
│ PostgreSQL  │ │  Redis         │
│ (Persistence│ │ (Cache +       │
│  + Queries) │ │  Broker)       │
└────────────┘ └────────────────┘
    │
    ▼
┌──────────────────────────┐
│  Django REST API         │
│  GET /api/shows/         │
│  GET /api/shows/{id}     │
│  GET /api/shows/stats/   │
│  GET /api/shows/recent/  │
└──────────────────────────┘

Async Processing:
┌──────────────────────┐
│  Celery Tasks        │
│  • ingest_tvmaze     │
│  • cleanup_old_logs  │
└──────────────────────┘
```

---

## 🛠️ Stack technique

| Composant | Technologie | Version |
|-----------|-------------|---------|
| **Langage** | Python | 3.11 |
| **Framework Web** | Django | 4.2 |
| **API REST** | Django REST Framework | 3.14 |
| **Base de données** | PostgreSQL | 15 |
| **Cache** | Redis | 7 |
| **Queue/Broker** | Celery | 5.3 |
| **Validation** | Pydantic | 2.5 |
| **Tests** | Pytest | 7.4 |
| **Containerisation** | Docker + Docker Compose | Latest |
| **Serveur WSGI** | Gunicorn | 21.2 |

---

## 📁 Structure du projet

```
partner-content-ingestion/
│
├── app/
│   ├── __init__.py                 # Celery setup
│   ├── settings.py                 # Configuration Django
│   ├── urls.py                     # Routes API
│   ├── celery.py                   # Configuration Celery
│   ├── wsgi.py                     # WSGI application
│   │
│   ├── shows/                      # Application Django pour Shows
│   │   ├── models.py               # Modèle Show
│   │   ├── serializers.py          # Sérialisation REST
│   │   ├── views.py                # ViewSets REST
│   │   ├── apps.py
│   │   └── __init__.py
│   │
│   └── ingestion/                  # Application Ingestion
│       ├── services/
│       │   ├── __init__.py
│       │   ├── fetcher.py          # Récupération TVMaze
│       │   ├── validator.py        # Validation Pydantic
│       │   ├── mapper.py           # Mapping métier
│       │   └── duplicate_detector.py # Détection doublons Redis
│       ├── tasks.py                # Tâches Celery
│       ├── tests/
│       │   ├── __init__.py
│       │   ├── conftest.py         # Fixtures pytest
│       │   ├── test_validator.py
│       │   ├── test_mapper.py
│       │   ├── test_duplicate_detector.py
│       │   └── test_shows.py
│       ├── apps.py
│       └── __init__.py
│
├── docker/
│   ├── Dockerfile                  # Image multi-stage
│   └── docker-compose.yml          # Orchestration services
│
├── manage.py                        # CLI Django
├── requirements.txt                 # Dépendances Python
├── pytest.ini                       # Configuration pytest
├── .env.example                     # Variables d'environnement
├── .gitignore
└── README.md                        # Cette doc
```

---

## 🚀 Démarrage rapide avec Docker

### Prérequis
- Docker & Docker Compose installés
- 2GB RAM minimum
- Port 8000 disponible (Django)
- Port 5432 disponible (PostgreSQL)
- Port 6379 disponible (Redis)

### Installation et lancement

```bash
# 1. Cloner et naviguer
cd partner-content-ingestion

# 2. Créer .env depuis exemple
cp .env.example .env

# 3. Construire et lancer les services
docker-compose up --build

# 4. Migrations de base de données (dans un autre terminal)
docker-compose exec web python manage.py migrate

# 5. Créer un superuser (optionnel)
docker-compose exec web python manage.py createsuperuser

# 6. Vérifier que tout fonctionne
curl http://localhost:8000/api/shows/
```

Les services seront disponibles à :
- **API REST** : http://localhost:8000/api/shows/
- **PostgreSQL** : localhost:5432 (postgres/postgres)
- **Redis** : localhost:6379

---

## 🔄 Flux d'ingestion

### 1. Déclenchement
```bash
# Déclencher manuellement l'ingestion
docker-compose exec celery celery -A app call app.ingestion.tasks.ingest_tvmaze_shows

# OU attendre le scheduler (toutes les 6 heures par défaut)
```

### 2. Processus d'ingestion

```
TVMaze API → Fetcher
    ↓
Raw Data → Validator (Pydantic)
    ↓
Valid Data → Duplicate Detector (Redis)
    ↓
New Data → Mapper
    ↓
Model Dicts → Bulk Insert (PostgreSQL, transactions atomiques)
    ↓
Mark Ingested in Redis
    ↓
Return Stats & Logs
```

### 3. Logs d'ingestion
```bash
# Voir les logs en temps réel
docker-compose logs -f celery

# Voir les logs Django
docker-compose logs -f web
```

---

## 📊 Modèle métier

### Show Model

```python
class Show(models.Model):
    # IDs
    partner_id = models.IntegerField(unique=True)  # Clé TVMaze
    
    # Contenu
    title = models.CharField(max_length=255)
    language = models.CharField(max_length=50, null=True)
    runtime = models.IntegerField(null=True)
    premiered = models.DateField(null=True)
    genre = models.CharField(max_length=255, null=True)
    status = models.CharField(max_length=50, null=True)
    officialSite = models.URLField(null=True)
    summary = models.TextField(null=True)
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    synced_at = models.DateTimeField(null=True)
```

---

## 🔗 API REST

### Endpoints disponibles

#### Lister tous les shows
```bash
GET /api/shows/
```

**Parameters:**
- `search=<string>` : Recherche par titre, langue, genre
- `ordering=<field>` : Trier par champ (prefix `-` pour descending)
- `page=<int>` : Pagination

**Exemple:**
```bash
curl "http://localhost:8000/api/shows/?search=Breaking&ordering=-created_at&page=1"
```

#### Récupérer un show spécifique
```bash
GET /api/shows/{id}/
```

#### 10 derniers shows ajoutés
```bash
GET /api/shows/recent/
```

#### Statistiques d'ingestion
```bash
GET /api/shows/stats/
```

**Réponse:**
```json
{
  "total_shows": 254,
  "added_last_24h": 15,
  "top_languages": [
    {"language": "English", "count": 180},
    {"language": "French", "count": 35},
    {"language": "German", "count": 20}
  ]
}
```

---

## ✅ Tests

### Exécuter les tests
```bash
# Tous les tests
docker-compose exec web pytest

# Tests spécifiques
docker-compose exec web pytest app/ingestion/tests/test_validator.py -v

# Avec coverage
docker-compose exec web pytest --cov=app --cov-report=html

# Mode verbose
docker-compose exec web pytest -v -s
```

### Suites de tests implémentées

1. **test_validator.py**
   - Validation Pydantic
   - Conversion formats (genres, HTML)
   - Gestion champs optionnels
   - Erreurs validation

2. **test_mapper.py**
   - Mapping Show → Model
   - Conversion batch
   - Gestion champs null

3. **test_duplicate_detector.py**
   - Détection doublons
   - Batch marking Redis
   - Gestion erreurs Redis
   - Fallback when disabled

4. **test_shows.py**
   - Modèle Show
   - ViewSet API
   - Recherche/filtrage
   - Endpoints stats

---

## 🔐 Configuration et variables d'environnement

Voir `.env.example` :

```env
# Django
DEBUG=False
SECRET_KEY=your-prod-key
ALLOWED_HOSTS=yourdomain.com

# PostgreSQL
DB_ENGINE=django.db.backends.postgresql
DB_NAME=content_ingestion
DB_USER=postgres
DB_PASSWORD=secure-password
DB_HOST=db
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0
REDIS_CACHE_URL=redis://redis:6379/1

# Celery
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

# TVMaze API
TVMAZE_BASE_URL=https://api.tvmaze.com
TVMAZE_BATCH_SIZE=100

# Logging
LOG_LEVEL=INFO
```

---

## 🛡️ Sécurité & Optimisations

### Optimisations
- ✅ **Bulk Insert** : `bulk_create()` + transactions
- ✅ **Redis Cache** : Détection doublons O(1)
- ✅ **Connection Pooling** : PostgreSQL
- ✅ **Multi-stage Docker** : Images légères
- ✅ **Health Checks** : Monitoring automatique

### Sécurité
- ✅ **Gunicorn** : Non-root user
- ✅ **env secrets** : Variables sensibles
- ✅ **SQL Injection** : ORM Django
- ✅ **Validation** : Pydantic strict
- ✅ **HTTPS ready** : Gunicorn prêt

---

## 📈 Monitoring et Logs

### Logs disponibles

```bash
# Logs Django + Ingestion
docker-compose logs -f web

# Logs Celery Worker
docker-compose logs -f celery

# Logs Celery Beat
docker-compose logs -f celery-beat

# Base de données
docker-compose logs -f db

# Redis
docker-compose logs -f redis
```

### Health checks
```bash
# État services
docker-compose ps

# Test API
curl http://localhost:8000/api/shows/

# Test DB
docker-compose exec db pg_isready -U postgres

# Test Redis
docker-compose exec redis redis-cli ping
```

---

## 🚀 Déploiement en production

### Checklist pré-prod

- [ ] Définir `SECRET_KEY` sécurisé
- [ ] Mettre `DEBUG=False`
- [ ] Configurer `ALLOWED_HOSTS`
- [ ] HTTPS/SSL en reverse proxy
- [ ] Logs centralisés (ELK, etc.)
- [ ] Backups PostgreSQL
- [ ] Monitoring Celery (Flower)
- [ ] Rate limiting API activé
- [ ] DB migrations testées
- [ ] Health checks en place

### Exemple production (AWS ECS/RDS)

```bash
# Push image
docker build -f docker/Dockerfile -t 123456.dkr.ecr.us-east-1.amazonaws.com/content-ingestion:latest .
aws ecr get-login-password | docker login --username AWS --password-stdin 123456.dkr.ecr.us-east-1.amazonaws.com
docker push 123456.dkr.ecr.us-east-1.amazonaws.com/content-ingestion:latest
```

---

## 🆘 Troubleshooting

### "Connection refused" sur base de données
```bash
# Vérifier que db est healthy
docker-compose ps
# Attendre quelques secondes et réessayer
docker-compose logs db
```

### Celery ne traite pas les tâches
```bash
# Vérifier Redis
docker-compose exec redis redis-cli ping
# Vérifier Celery worker
docker-compose logs celery
# Redémarrer
docker-compose restart celery
```

### "No such table" errors
```bash
# Exécuter les migrations
docker-compose exec web python manage.py migrate
```

### Cache Redis obsolète
```bash
# Vider le cache
docker-compose exec redis redis-cli FLUSHALL
```

---

## 📚 Ressources

- **Django** : https://docs.djangoproject.com/
- **DRF** : https://www.django-rest-framework.org/
- **Celery** : https://docs.celeryproject.io/
- **Pydantic** : https://docs.pydantic.dev/
- **TVMaze API** : https://www.tvmaze.com/api
- **PostgreSQL** : https://www.postgresql.org/docs/
- **Redis** : https://redis.io/docs/

---

## 📝 Licence

Propriétaire - Free TV

---

## 👥 Support

Pour toute question ou problème :
- 📧 Email : dev-team@freetv.com
- 🔗 Slack : #content-ingestion
- 📋 Jira : PROJECT-INGESTION

---

**Version** : 1.0.0  
**Dernière mise à jour** : Janvier 2025
