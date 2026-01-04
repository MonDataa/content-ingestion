"""
TVMaze API fetcher service.
"""
import logging
import requests
from typing import Optional, List
from django.conf import settings

logger = logging.getLogger(__name__)


class TVMazeFetcher:
    """Handles fetching data from TVMaze API."""
    
    def __init__(self, base_url: Optional[str] = None, batch_size: Optional[int] = None):
        """
        Initialize TVMaze fetcher.
        
        Args:
            base_url: TVMaze API base URL
            batch_size: Number of shows to fetch per request
        """
        self.base_url = base_url or settings.TVMAZE_BASE_URL
        self.batch_size = batch_size or settings.TVMAZE_BATCH_SIZE
        self.timeout = settings.TVMAZE_REQUEST_TIMEOUT
    
    def fetch_shows(self, page: int = 0) -> Optional[List[dict]]:
        """
        Fetch shows from TVMaze API with pagination.
        
        Args:
            page: Page number (0-indexed)
            
        Returns:
            List of show dictionaries or None if error
        """
        url = f"{self.base_url}/shows"
        params = {
            'page': page
        }
        
        try:
            logger.info(f"Fetching TVMaze shows from page {page}")
            response = requests.get(
                url,
                params=params,
                timeout=self.timeout,
                headers={'User-Agent': 'partner-content-ingestion/1.0'}
            )
            response.raise_for_status()
            
            shows = response.json()
            logger.info(f"Successfully fetched {len(shows)} shows from TVMaze (page {page})")
            return shows
            
        except requests.exceptions.Timeout:
            logger.error(f"Timeout fetching TVMaze shows (page {page})")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching TVMaze shows (page {page}): {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching TVMaze shows (page {page}): {str(e)}")
            return None
    
    def fetch_all_shows(self, max_pages: Optional[int] = None) -> List[dict]:
        """
        Fetch all shows from TVMaze with pagination.
        
        Args:
            max_pages: Maximum number of pages to fetch (for testing)
            
        Returns:
            List of all show dictionaries
        """
        all_shows = []
        page = 0
        
        while True:
            if max_pages and page >= max_pages:
                logger.info(f"Reached max_pages limit ({max_pages})")
                break
            
            shows = self.fetch_shows(page=page)
            if not shows:
                logger.info(f"No more shows to fetch (page {page})")
                break
            
            all_shows.extend(shows)
            page += 1
            
            logger.info(f"Total shows fetched so far: {len(all_shows)}")
        
        return all_shows
