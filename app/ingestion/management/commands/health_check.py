"""
Admin management command for system health checks.
"""
from django.core.management.base import BaseCommand
from app.utils import IngestionStats, PerformanceOptimizations


class Command(BaseCommand):
    help = 'Run system health checks and diagnostics'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed information',
        )
    
    def handle(self, *args, **options):
        verbose = options.get('verbose', False)
        
        self.stdout.write(self.style.SUCCESS('\n🏥 SYSTEM HEALTH CHECK\n'))
        
        # Health check
        health = IngestionStats.health_check()
        self.stdout.write(self.style.SUCCESS('Status:'))
        self._print_status('Database', health['database'])
        self._print_status('Redis', health['redis'])
        self._print_status('Celery', health['celery'])
        self._print_status('Overall', health['overall'], is_overall=True)
        
        # Database stats
        self.stdout.write(self.style.SUCCESS('\n📊 Database Statistics:'))
        db_stats = IngestionStats.get_database_stats()
        for key, value in db_stats.items():
            self.stdout.write(f'  {key}: {value}')
        
        # Redis stats
        self.stdout.write(self.style.SUCCESS('\n🗄️  Redis Status:'))
        redis_stats = IngestionStats.get_redis_stats()
        for key, value in redis_stats.items():
            self.stdout.write(f'  {key}: {value}')
        
        # Optional detailed info
        if verbose:
            self.stdout.write(self.style.SUCCESS('\n📈 Detailed Metrics:'))
            
            # Database size
            try:
                db_size = PerformanceOptimizations.get_database_size()
                self.stdout.write(f'  Database Size: {db_size}')
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'  Database Size: Error - {e}'))
            
            # Table stats
            try:
                table_stats = PerformanceOptimizations.get_table_stats()
                self.stdout.write('  Tables:')
                for table in table_stats:
                    self.stdout.write(
                        f"    {table['tablename']}: {table['size']} ({table['row_count']} rows)"
                    )
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'  Table stats: Error - {e}'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ Health check complete!\n'))
    
    def _print_status(self, name, status, is_overall=False):
        """Print status with appropriate styling."""
        if status:
            symbol = '✅'
            style = self.style.SUCCESS
        else:
            symbol = '❌'
            style = self.style.ERROR
        
        suffix = ' (Overall)' if is_overall else ''
        self.stdout.write(style(f'  {symbol} {name}{suffix}'))
