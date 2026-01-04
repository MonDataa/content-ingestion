"""
Post-deployment initialization script.
Run this after 'docker-compose up' to initialize the application.
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from django.core.management import execute_from_command_line
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def run_migrations():
    """Run database migrations."""
    logger.info("🔄 Running database migrations...")
    try:
        execute_from_command_line(['manage.py', 'migrate'])
        logger.info("✅ Migrations completed")
        return True
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        return False


def collect_static():
    """Collect static files."""
    logger.info("📦 Collecting static files...")
    try:
        execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])
        logger.info("✅ Static files collected")
        return True
    except Exception as e:
        logger.error(f"⚠️  Static collection failed: {e}")
        return True  # Not critical


def create_cache_table():
    """Create cache table (if using database cache)."""
    logger.info("🗄️  Creating cache table...")
    try:
        execute_from_command_line(['manage.py', 'createcachetable'])
        logger.info("✅ Cache table created")
        return True
    except Exception as e:
        logger.warning(f"⚠️  Cache table creation skipped: {e}")
        return True  # Not critical


def check_database():
    """Check database connectivity."""
    logger.info("🔍 Checking database connectivity...")
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        logger.info("✅ Database connection OK")
        return True
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return False


def check_redis():
    """Check Redis connectivity."""
    logger.info("🔍 Checking Redis connectivity...")
    try:
        from django.core.cache import cache
        cache.set('init_test', 'ok', 10)
        value = cache.get('init_test')
        cache.delete('init_test')
        if value == 'ok':
            logger.info("✅ Redis connection OK")
            return True
        else:
            raise Exception("Cache set/get failed")
    except Exception as e:
        logger.warning(f"⚠️  Redis check failed (continuing anyway): {e}")
        return False


def main():
    """Run all initialization steps."""
    logger.info("\n" + "="*60)
    logger.info("🚀 INITIALIZING PARTNER CONTENT INGESTION")
    logger.info("="*60 + "\n")
    
    steps = [
        ("Database Check", check_database),
        ("Redis Check", check_redis),
        ("Migrations", run_migrations),
        ("Static Files", collect_static),
    ]
    
    results = {}
    for name, step in steps:
        logger.info(f"\n📋 {name}...")
        try:
            results[name] = step()
        except Exception as e:
            logger.error(f"❌ {name} failed: {e}")
            results[name] = False
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("📊 INITIALIZATION SUMMARY")
    logger.info("="*60)
    
    for name, success in results.items():
        status = "✅" if success else "❌"
        logger.info(f"{status} {name}")
    
    all_success = all(results.values())
    
    if all_success:
        logger.info("\n✅ Initialization completed successfully!")
        logger.info("\n🌐 Application is ready at: http://localhost:8000/api/shows/")
        logger.info("📚 Documentation: http://localhost:8000/api/")
        return 0
    else:
        logger.error("\n❌ Initialization failed! Check the logs above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
