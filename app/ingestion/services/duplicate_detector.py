"""
Redis-based duplicate detection service.
"""
import logging
from typing import Set
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


class DuplicateDetector:
    """Manages duplicate show detection using Redis."""
    
    # Redis key for tracking ingested shows
    INGESTED_SHOWS_KEY = 'tvmaze:ingested_shows'
    INGESTION_BATCH_KEY = 'tvmaze:ingestion_batch:{batch_id}'
    
    def __init__(self, use_redis: bool = True):
        """
        Initialize duplicate detector.
        
        Args:
            use_redis: Whether to use Redis for tracking (defaults to settings)
        """
        self.use_redis = use_redis
    
    def is_duplicate(self, partner_id: int) -> bool:
        """
        Check if show was already ingested.
        
        Args:
            partner_id: TVMaze show ID
            
        Returns:
            True if show already exists, False otherwise
        """
        if not self.use_redis:
            return False
        
        try:
            key = self._make_key(partner_id)
            return cache.get(key) is not None
        except Exception as e:
            logger.error(f"Error checking duplicate for partner_id {partner_id}: {str(e)}")
            return False
    
    def mark_as_ingested(self, partner_id: int, ttl: int = None) -> bool:
        """
        Mark show as ingested in Redis.
        
        Args:
            partner_id: TVMaze show ID
            ttl: Time to live in seconds (default: 1 year)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.use_redis:
            return False
        
        try:
            key = self._make_key(partner_id)
            ttl = ttl or (365 * 24 * 60 * 60)  # 1 year
            cache.set(key, 1, timeout=ttl)
            return True
        except Exception as e:
            logger.error(f"Error marking partner_id {partner_id} as ingested: {str(e)}")
            return False
    
    def mark_batch_as_ingested(self, partner_ids: list[int], ttl: int = None) -> bool:
        """
        Mark multiple shows as ingested.
        
        Args:
            partner_ids: List of TVMaze show IDs
            ttl: Time to live in seconds
            
        Returns:
            True if successful, False otherwise
        """
        if not self.use_redis:
            return False
        
        try:
            ttl = ttl or (365 * 24 * 60 * 60)  # 1 year
            pipeline = cache._cache.pipeline()
            
            for partner_id in partner_ids:
                key = self._make_key(partner_id)
                pipeline.set(key, 1, ex=ttl)
            
            pipeline.execute()
            logger.info(f"Marked {len(partner_ids)} shows as ingested")
            return True
        except Exception as e:
            logger.error(f"Error marking batch as ingested: {str(e)}")
            return False
    
    def get_ingested_count(self) -> int:
        """
        Get count of ingested shows (approximate, for monitoring).
        
        Returns:
            Count of ingested shows
        """
        if not self.use_redis:
            return 0
        
        try:
            # Note: In production, use Redis INFO or dedicated counter
            pattern = f"{self.INGESTED_SHOWS_KEY}:*"
            # This is approximate and should be replaced with proper Redis scanning
            return 0  # Placeholder
        except Exception as e:
            logger.error(f"Error getting ingested count: {str(e)}")
            return 0
    
    @staticmethod
    def _make_key(partner_id: int) -> str:
        """Generate Redis key for partner ID."""
        return f"tvmaze:show:{partner_id}"
    
    def clear_all(self) -> bool:
        """Clear all ingested show markers (use with caution)."""
        if not self.use_redis:
            return False
        
        try:
            cache.delete(self.INGESTED_SHOWS_KEY)
            logger.warning("Cleared all ingested show markers from Redis")
            return True
        except Exception as e:
            logger.error(f"Error clearing ingested markers: {str(e)}")
            return False
