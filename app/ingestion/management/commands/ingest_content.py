"""
Management command to trigger content ingestion.
"""
from django.core.management.base import BaseCommand
from app.ingestion.tasks import ingest_tvmaze_shows


class Command(BaseCommand):
    help = 'Manually trigger TVMaze content ingestion'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--max-pages',
            type=int,
            default=None,
            help='Maximum number of pages to fetch (for testing)',
        )
        parser.add_argument(
            '--async',
            action='store_true',
            help='Run as async Celery task (default: sync)',
        )
    
    def handle(self, *args, **options):
        max_pages = options.get('max_pages')
        use_async = options.get('async', False)
        
        self.stdout.write(
            self.style.SUCCESS('🚀 Starting TVMaze content ingestion...')
        )
        
        try:
            if use_async:
                # Schedule as async task
                task = ingest_tvmaze_shows.delay(max_pages=max_pages)
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Task scheduled with ID: {task.id}')
                )
            else:
                # Run synchronously
                result = ingest_tvmaze_shows(max_pages=max_pages)
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Ingestion completed!')
                )
                self.stdout.write(self.style.SUCCESS(f'\nResults:'))
                for key, value in result.items():
                    self.stdout.write(f'  {key}: {value}')
        
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error: {str(e)}')
            )
