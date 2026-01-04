#!/usr/bin/env bash
# Useful commands reference for the project

cat << 'EOF'
╔════════════════════════════════════════════════════════════════════════════╗
║                    USEFUL COMMANDS REFERENCE                              ║
╚════════════════════════════════════════════════════════════════════════════╝

🚀 STARTUP & BASIC OPERATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Start all services:
  $ docker-compose up --build

Start in background:
  $ docker-compose up -d --build

Stop all services:
  $ docker-compose down

Restart specific service:
  $ docker-compose restart web
  $ docker-compose restart celery
  $ docker-compose restart redis
  $ docker-compose restart db

View running services:
  $ docker-compose ps

View service logs:
  $ docker-compose logs -f web          # Django logs
  $ docker-compose logs -f celery       # Celery worker logs
  $ docker-compose logs -f celery-beat  # Scheduler logs
  $ docker-compose logs -f redis        # Redis logs
  $ docker-compose logs -f db           # Database logs

View logs with timestamps:
  $ docker-compose logs -f --timestamps web

View last N lines:
  $ docker-compose logs --tail=100 web


🗄️  DATABASE OPERATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Run migrations:
  $ docker-compose exec web python manage.py migrate

Create new migration:
  $ docker-compose exec web python manage.py makemigrations

Show migration status:
  $ docker-compose exec web python manage.py showmigrations

Create superuser:
  $ docker-compose exec web python manage.py createsuperuser

Connect to PostgreSQL:
  $ docker-compose exec db psql -U postgres -d content_ingestion

Run Django shell:
  $ docker-compose exec web python manage.py shell

Collect static files:
  $ docker-compose exec web python manage.py collectstatic --noinput

Clear database (careful!):
  $ docker-compose exec web python manage.py flush


🧪 TESTING & CODE QUALITY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Run all tests:
  $ docker-compose exec web pytest

Run tests with verbose output:
  $ docker-compose exec web pytest -v

Run tests with print statements:
  $ docker-compose exec web pytest -v -s

Run specific test file:
  $ docker-compose exec web pytest app/ingestion/tests/test_validator.py -v

Run specific test:
  $ docker-compose exec web pytest app/ingestion/tests/test_validator.py::TestValidateTVMazeShow::test_valid_show -v

Run tests with coverage:
  $ docker-compose exec web pytest --cov=app --cov-report=html

View coverage report:
  Open htmlcov/index.html in browser

Run tests matching pattern:
  $ docker-compose exec web pytest -k "validator" -v


📊 INGESTION & DATA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Manually trigger ingestion (sync):
  $ docker-compose exec web python manage.py ingest_content

Trigger ingestion (async):
  $ docker-compose exec web python manage.py ingest_content --async

Trigger with max pages (testing):
  $ docker-compose exec web python manage.py ingest_content --max-pages=2

Check ingestion health:
  $ docker-compose exec web python manage.py health_check

Check detailed health:
  $ docker-compose exec web python manage.py health_check --verbose

Celery task inspection:
  $ docker-compose exec celery celery -A app inspect active

List registered tasks:
  $ docker-compose exec celery celery -A app inspect registered

Purge pending tasks:
  $ docker-compose exec celery celery -A app purge


💾 CACHE & REDIS OPERATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Connect to Redis CLI:
  $ docker-compose exec redis redis-cli

Test Redis connection:
  $ docker-compose exec redis redis-cli ping

Flush all cache:
  $ docker-compose exec redis redis-cli FLUSHALL

Flush specific database (cache):
  $ docker-compose exec redis redis-cli SELECT 1 FLUSHDB

Get cache info:
  $ docker-compose exec redis redis-cli INFO stats

Monitor Redis commands:
  $ docker-compose exec redis redis-cli MONITOR

Check Redis memory:
  $ docker-compose exec redis redis-cli INFO memory


🔍 DEBUGGING & INSPECTION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Enter web container shell:
  $ docker-compose exec web /bin/bash

Enter database container:
  $ docker-compose exec db bash

Inspect Django container:
  $ docker inspect content-ingestion-web | grep -A 10 "Env"

View environment variables:
  $ docker-compose exec web python -c "import os; print('\n'.join([f'{k}={v}' for k,v in os.environ.items()]))"

Check Python version:
  $ docker-compose exec web python --version

List installed packages:
  $ docker-compose exec web pip list

Install package:
  $ docker-compose exec web pip install <package-name>


🌐 API TESTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

List all shows:
  $ curl http://localhost:8000/api/shows/

Get show details:
  $ curl http://localhost:8000/api/shows/1/

Search shows:
  $ curl "http://localhost:8000/api/shows/?search=Breaking"

Get recent shows:
  $ curl http://localhost:8000/api/shows/recent/

Get statistics:
  $ curl http://localhost:8000/api/shows/stats/

Pretty print JSON (requires jq):
  $ curl -s http://localhost:8000/api/shows/stats/ | jq '.'

Count shows:
  $ curl -s http://localhost:8000/api/shows/?page=1 | jq '.count'

Get all shows (Python):
  $ docker-compose exec web python -c "
    import requests
    page = 1
    count = 0
    while True:
        r = requests.get(f'http://localhost:8000/api/shows/?page={page}')
        data = r.json()
        count += len(data['results'])
        if data['next']:
            page += 1
        else:
            break
    print(f'Total shows: {data[\"count\"]}')"


🔐 SECURITY & SECRETS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Generate Django SECRET_KEY:
  $ python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

Generate random password:
  $ openssl rand -base64 32

Check .env file (hidden secrets):
  $ cat .env

Rotate database password:
  # Update in .env, then:
  $ docker-compose down
  $ docker-compose up -d

Scan for exposed secrets:
  $ git log -p | grep -i "password\|secret\|key"


📈 PERFORMANCE & MONITORING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Monitor system resources:
  $ docker stats

Monitor Docker compose services:
  $ watch -n 1 'docker-compose ps'

Get service resource limits:
  $ docker inspect content-ingestion-web | grep -A 5 "Memory"

Check slow queries in PostgreSQL:
  $ docker-compose exec db psql -U postgres -d content_ingestion -c \
    "SELECT query, calls, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

Get database size:
  $ docker-compose exec db psql -U postgres -d content_ingestion -c \
    "SELECT pg_size_pretty(pg_database_size('content_ingestion'));"


🧹 CLEANUP & MAINTENANCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Remove all stopped containers:
  $ docker-compose down
  $ docker container prune -f

Remove all unused images:
  $ docker image prune -a -f

Remove all unused volumes:
  $ docker volume prune -f

Remove specific volume:
  $ docker volume rm content-ingestion_postgres_data

Full cleanup (danger!):
  $ docker-compose down -v
  $ docker system prune -a --volumes

Clear logs:
  $ docker-compose exec web rm -rf logs/*


🔄 DEVELOPMENT WORKFLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Make code changes → Code is mounted as volume
Restart service:
  $ docker-compose restart web

Watch for changes (auto-reload):
  # Django development server (not recommended with Gunicorn)
  $ docker-compose exec web python manage.py runserver 0.0.0.0:8000

Rebuild image after dependency changes:
  $ docker-compose build --no-cache web

Update requirements:
  1. Edit requirements.txt
  2. Rebuild image:
  $ docker-compose build --no-cache web
  3. Restart service:
  $ docker-compose up -d web


📚 DOCUMENTATION VIEWING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

View README:
  $ cat README.md | less

View deployment guide:
  $ cat DEPLOYMENT.md | less

View API docs:
  $ cat API_DOCUMENTATION.md | less

View project structure:
  $ cat PROJECT_STRUCTURE.md | less

View quick start:
  $ cat QUICKSTART.md | less

View this file:
  $ bash USEFUL_COMMANDS.sh


💡 PRO TIPS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Use aliases for common commands:
  alias dc='docker-compose'
  alias dcl='docker-compose logs -f'
  dc ps  # Same as: docker-compose ps

Monitor multiple services:
  $ docker-compose logs -f web celery db

Use Python directly:
  $ docker-compose exec web python manage.py shell_plus

Bulk load test data:
  $ docker-compose exec web python manage.py ingest_content --max-pages=5

Watch tests run:
  $ watch -n 1 'docker-compose exec -T web pytest --tb=no -q'

Profile code:
  $ docker-compose exec web python -m cProfile manage.py ingest_content

╔════════════════════════════════════════════════════════════════════════════╗
║           For more detailed information, see the documentation             ║
║                   README.md | DEPLOYMENT.md | etc.                        ║
╚════════════════════════════════════════════════════════════════════════════╝
EOF
