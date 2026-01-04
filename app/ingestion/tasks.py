"""
Celery tasks for content ingestion.
"""
import logging
from celery import shared_task
from django.db import transaction
from django.utils import timezone
from django.conf import settings

from app.shows.models import Show
from .services.fetcher import TVMazeFetcher
from .services.validator import validate_tvmaze_show
from .services.mapper import ShowMapper
from .services.duplicate_detector import DuplicateDetector

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def ingest_tvmaze_shows(self, max_pages=None):
    """
    Celery task to ingest shows from TVMaze API.
    
    Args:
        max_pages: Optional maximum pages to fetch (for testing)
        
    Returns:
        Dictionary with ingestion stats
    """
    logger.info("Starting TVMaze shows ingestion task")
    
    try:
        fetcher = TVMazeFetcher()
        duplicate_detector = DuplicateDetector()
        
        # Fetch all shows
        logger.info("Fetching shows from TVMaze API...")
        raw_shows = fetcher.fetch_all_shows(max_pages=max_pages)
        logger.info(f"Fetched {len(raw_shows)} shows from TVMaze")
        
        # Validate and filter
        valid_shows = []
        duplicates = []
        validation_errors = []
        
        for raw_show in raw_shows:
            # Validate
            validation_result = validate_tvmaze_show(raw_show)
            
            if not validation_result.is_valid:
                validation_errors.append({
                    'partner_id': raw_show.get('id'),
                    'error': validation_result.errors
                })
                continue
            
            # Check duplicates
            if duplicate_detector.is_duplicate(validation_result.data.id):
                duplicates.append(validation_result.data.id)
                continue
            
            valid_shows.append(validation_result.data)
        
        logger.info(f"Valid shows: {len(valid_shows)}, Duplicates: {len(duplicates)}, Errors: {len(validation_errors)}")
        
        # Map to model dicts
        model_dicts = ShowMapper.map_validated_shows(valid_shows)
        
        # Bulk insert with optimization
        created_count = bulk_insert_shows(model_dicts)
        
        # Mark as ingested in Redis
        if valid_shows:
            partner_ids = [show.id for show in valid_shows]
            duplicate_detector.mark_batch_as_ingested(partner_ids)
        
        stats = {
            'fetched': len(raw_shows),
            'valid': len(valid_shows),
            'created': created_count,
            'duplicates': len(duplicates),
            'errors': len(validation_errors),
            'timestamp': timezone.now().isoformat(),
        }
        
        logger.info(f"Ingestion completed: {stats}")
        return stats
        
    except Exception as exc:
        logger.error(f"Error in ingest_tvmaze_shows: {str(exc)}", exc_info=True)
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))


def bulk_insert_shows(show_dicts: list[dict]) -> int:
    """
    Bulk insert shows into database using transactions.
    
    Args:
        show_dicts: List of show dictionaries
        
    Returns:
        Number of shows created
    """
    if not show_dicts:
        return 0
    
    created_count = 0
    
    try:
        with transaction.atomic():
            # Use bulk_create for optimal performance
            # Set batch_size to avoid memory issues with large datasets
            batch_size = settings.TVMAZE_BATCH_SIZE
            
            shows = [Show(**show_dict) for show_dict in show_dicts]
            created = Show.objects.bulk_create(
                shows,
                batch_size=batch_size,
                ignore_conflicts=True
            )
            created_count = len(created)
            
            logger.info(f"Bulk inserted {created_count} shows into database")
            
    except Exception as e:
        logger.error(f"Error in bulk_insert_shows: {str(e)}", exc_info=True)
        raise
    
    return created_count


@shared_task
def cleanup_old_logs():
    """Periodic task to cleanup old ingestion logs."""
    from datetime import timedelta
    from django.utils import timezone
    
    logger.info("Starting cleanup of old logs")
    # Implement log cleanup if using a separate Log model
    return {'status': 'cleanup_completed'}
