"""
Utility functions for content ingestion.
"""
import logging
from django.utils import timezone
from django.db import connection
from django.conf import settings

logger = logging.getLogger(__name__)


class IngestionStats:
    """Helper class for ingestion statistics."""
    
    @staticmethod
    def get_database_stats():
        """Get database statistics."""
        from app.shows.models import Show
        
        total = Show.objects.count()
        last_hour = Show.objects.filter(
            created_at__gte=timezone.now() - timezone.timedelta(hours=1)
        ).count()
        last_day = Show.objects.filter(
            created_at__gte=timezone.now() - timezone.timedelta(days=1)
        ).count()
        
        return {
            'total_shows': total,
            'added_last_hour': last_hour,
            'added_last_day': last_day,
        }
    
    @staticmethod
    def get_redis_stats():
        """Get Redis statistics."""
        from django.core.cache import cache
        
        try:
            # This is a simple ping test
            cache.set('test_key', 'test_value', 10)
            value = cache.get('test_key')
            cache.delete('test_key')
            
            return {
                'status': 'connected',
                'test_key': value == 'test_value'
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    @staticmethod
    def get_celery_stats():
        """Get Celery worker statistics."""
        from celery.app import current_app
        
        try:
            inspect = current_app.control.inspect()
            active = inspect.active()
            registered = inspect.registered()
            
            return {
                'active_tasks': sum(len(v) for v in active.values()) if active else 0,
                'registered_tasks': len(registered.get('celery@*', [])) if registered else 0,
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    @staticmethod
    def health_check():
        """Perform comprehensive health check."""
        db_ok = False
        redis_ok = False
        celery_ok = False
        
        # Check database
        try:
            from app.shows.models import Show
            Show.objects.count()
            db_ok = True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
        
        # Check Redis
        redis_stats = IngestionStats.get_redis_stats()
        redis_ok = redis_stats.get('status') == 'connected'
        
        # Check Celery (optional, may not be critical)
        try:
            celery_stats = IngestionStats.get_celery_stats()
            celery_ok = 'error' not in celery_stats
        except:
            celery_ok = False
        
        return {
            'database': db_ok,
            'redis': redis_ok,
            'celery': celery_ok,
            'overall': db_ok and redis_ok,  # celery is optional
        }


class PerformanceOptimizations:
    """Performance optimization utilities."""
    
    @staticmethod
    def analyze_slow_queries(threshold_ms=1000):
        """Analyze slow queries from PostgreSQL."""
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT query, calls, total_time 
                FROM pg_stat_statements 
                WHERE total_time > %s 
                ORDER BY total_time DESC 
                LIMIT 10
            """, [threshold_ms])
            
            return cursor.fetchall()
    
    @staticmethod
    def get_database_size():
        """Get PostgreSQL database size."""
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT pg_size_pretty(pg_database_size(current_database())) as size;
            """)
            
            row = cursor.fetchone()
            return row[0] if row else 'Unknown'
    
    @staticmethod
    def get_table_stats():
        """Get stats for each table."""
        from app.shows.models import Show
        
        with connection.cursor() as cursor:
            cursor.execute(f"""
                SELECT 
                    schemaname,
                    tablename,
                    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
                    n_live_tup AS row_count
                FROM pg_stat_user_tables
                ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
            """)
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
