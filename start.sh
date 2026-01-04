#!/bin/bash
# Startup script for local development

set -e

echo "🚀 Starting Partner Content Ingestion Development Environment..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ .env created. Update it with your values if needed."
fi

echo "🐳 Building and starting Docker services..."
docker-compose up --build -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 10

echo "🔄 Running database migrations..."
docker-compose exec -T web python manage.py migrate

echo "📦 Collecting static files..."
docker-compose exec -T web python manage.py collectstatic --noinput

echo ""
echo "✅ All services started successfully!"
echo ""
echo "🌐 Services are available at:"
echo "   • API REST: http://localhost:8000/api/shows/"
echo "   • PostgreSQL: localhost:5432"
echo "   • Redis: localhost:6379"
echo ""
echo "📊 To create a superuser (optional):"
echo "   docker-compose exec web python manage.py createsuperuser"
echo ""
echo "🧪 To run tests:"
echo "   docker-compose exec web pytest"
echo ""
echo "📜 To trigger ingestion manually:"
echo "   docker-compose exec celery celery -A app call app.ingestion.tasks.ingest_tvmaze_shows"
echo ""
echo "📖 See README.md for more documentation."
