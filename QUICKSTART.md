#!/usr/bin/env bash
# Quick reference guide for the project

cat << 'EOF'
╔════════════════════════════════════════════════════════════════════════════╗
║          PARTNER CONTENT INGESTION - QUICK REFERENCE GUIDE                ║
╚════════════════════════════════════════════════════════════════════════════╝

📌 PROJECT INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Name:           Partner Content Ingestion
  Version:        1.0.0
  Status:         Production Ready ✅
  Stack:          Python 3.11 + Django + PostgreSQL + Redis + Celery
  API Source:     TVMaze (https://api.tvmaze.com)

📚 KEY DIRECTORIES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  app/shows/             → Models, Views, Serializers (API)
  app/ingestion/         → Fetcher, Validator, Mapper, Duplicate Detection
  app/ingestion/tests/   → Unit & Integration tests (pytest)
  docker/                → Dockerfile & docker-compose.yml
  
🚀 GETTING STARTED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  1. Initialize environment:
     $ cp .env.example .env

  2. Start all services:
     $ docker-compose up --build

  3. Run migrations (in another terminal):
     $ docker-compose exec web python manage.py migrate

  4. Verify setup:
     $ curl http://localhost:8000/api/shows/

🔗 API ENDPOINTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  GET  /api/shows/              → List all shows (paginated)
  GET  /api/shows/{id}/         → Retrieve a single show
  GET  /api/shows/recent/       → Get 10 most recent shows
  GET  /api/shows/stats/        → Get ingestion statistics

  Search:   ?search=Breaking
  Sort:     ?ordering=-created_at
  Paginate: ?page=2

🔄 MANAGING THE APPLICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Logs:
    $ docker-compose logs -f web           # Django logs
    $ docker-compose logs -f celery        # Celery worker logs

  Database:
    $ docker-compose exec web python manage.py dbshell

  Tests:
    $ docker-compose exec web pytest                    # Run all tests
    $ docker-compose exec web pytest -v --cov=app      # With coverage
    $ docker-compose exec web pytest app/ingestion/tests/test_validator.py

  Ingestion:
    $ docker-compose exec web python manage.py ingest_content
    $ docker-compose exec celery celery -A app call app.ingestion.tasks.ingest_tvmaze_shows

  Health Check:
    $ docker-compose exec web python manage.py health_check

📊 DATABASE & CACHE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  PostgreSQL:   localhost:5432  (postgres/postgres)
  Redis:        localhost:6379

  Connect to PostgreSQL:
    $ docker-compose exec db psql -U postgres -d content_ingestion

  Redis CLI:
    $ docker-compose exec redis redis-cli

⚙️  CONFIGURATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Main config file:     app/settings.py
  Environment vars:     .env
  Database migrations:  app/<app>/migrations/
  Celery tasks:         app/ingestion/tasks.py
  Task scheduler:       CELERY_BEAT_SCHEDULE in app/settings.py

🧪 TESTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Unit Tests (Validator, Mapper):
    ✓ app/ingestion/tests/test_validator.py
    ✓ app/ingestion/tests/test_mapper.py

  Integration Tests (Duplicate Detection, API):
    ✓ app/ingestion/tests/test_duplicate_detector.py
    ✓ app/ingestion/tests/test_shows.py

  Run with:
    $ pytest -v -s                # Verbose with print statements
    $ pytest --cov=app --cov-report=html  # Generate coverage report

📚 DOCUMENTATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  README.md              → Complete project documentation
  DEPLOYMENT.md         → Production deployment guide
  API_DOCUMENTATION.md  → API usage examples
  .env.example          → Environment variables reference

⚠️  COMMON ISSUES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Database connection error?
    → Check if 'db' service is healthy: docker-compose ps
    → Wait a few seconds and retry

  Celery not processing tasks?
    → Verify Redis connection: docker-compose logs redis
    → Restart worker: docker-compose restart celery

  "No such table" error?
    → Run migrations: docker-compose exec web python manage.py migrate

  Cache issues?
    → Flush Redis: docker-compose exec redis redis-cli FLUSHALL

🔐 SECURITY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  For production:
    ✓ Change SECRET_KEY in .env
    ✓ Set DEBUG=False
    ✓ Configure ALLOWED_HOSTS
    ✓ Use strong database password
    ✓ Enable HTTPS/TLS
    ✓ Set up backup strategy
    ✓ Enable database encryption

🚀 DEPLOYMENT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  See DEPLOYMENT.md for detailed instructions:
    → Local development setup
    → Staging deployment
    → Production deployment (AWS ECS/RDS)
    → Scaling and performance tuning
    → Monitoring and logs
    → Backup and disaster recovery

📞 HELP & SUPPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Documentation: README.md
  API Examples:  API_DOCUMENTATION.md
  Deployment:    DEPLOYMENT.md
  Issues:        Check application logs
  
  Email:  dev-team@freetv.com
  Slack:  #content-ingestion
  Jira:   PROJECT-INGESTION

╔════════════════════════════════════════════════════════════════════════════╗
║                     Version 1.0.0 - January 2025                          ║
║                         All systems ready! ✅                             ║
╚════════════════════════════════════════════════════════════════════════════╝
EOF
