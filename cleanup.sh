#!/bin/bash
# Cleanup script for development environment

echo "🧹 Cleaning up Partner Content Ingestion environment..."

echo "Stopping Docker services..."
docker-compose down

echo "Removing volumes (data will be lost)..."
read -p "Are you sure? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker-compose down -v
    echo "✅ Volumes removed"
else
    echo "⏸️  Skipped volume removal"
fi

echo "Removing Python cache..."
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true

echo "Removing pytest cache..."
rm -rf .pytest_cache 2>/dev/null || true

echo "✅ Cleanup complete!"
