"""
Tests for duplicate detection service.
"""
import pytest
from unittest.mock import patch, MagicMock
from app.ingestion.services.duplicate_detector import DuplicateDetector


class TestDuplicateDetector:
    """Tests for duplicate detection service."""
    
    @pytest.fixture
    def detector(self):
        """Create a duplicate detector instance."""
        return DuplicateDetector(use_redis=True)
    
    @patch('app.ingestion.services.duplicate_detector.cache')
    def test_is_duplicate_found(self, mock_cache, detector):
        """Test detection of existing show."""
        mock_cache.get.return_value = 1
        
        result = detector.is_duplicate(123)
        
        assert result is True
        mock_cache.get.assert_called_once()
    
    @patch('app.ingestion.services.duplicate_detector.cache')
    def test_is_duplicate_not_found(self, mock_cache, detector):
        """Test when show doesn't exist."""
        mock_cache.get.return_value = None
        
        result = detector.is_duplicate(456)
        
        assert result is False
    
    @patch('app.ingestion.services.duplicate_detector.cache')
    def test_mark_as_ingested(self, mock_cache, detector):
        """Test marking a show as ingested."""
        result = detector.mark_as_ingested(789)
        
        assert result is True
        mock_cache.set.assert_called_once()
    
    @patch('app.ingestion.services.duplicate_detector.cache')
    def test_mark_batch_as_ingested(self, mock_cache, detector):
        """Test marking multiple shows as ingested."""
        mock_pipeline = MagicMock()
        mock_cache._cache.pipeline.return_value = mock_pipeline
        
        partner_ids = [1, 2, 3, 4, 5]
        result = detector.mark_batch_as_ingested(partner_ids)
        
        assert result is True
        assert mock_pipeline.set.call_count == len(partner_ids)
        mock_pipeline.execute.assert_called_once()
    
    def test_make_key(self):
        """Test Redis key generation."""
        key = DuplicateDetector._make_key(123)
        
        assert key == 'tvmaze:show:123'
    
    @patch('app.ingestion.services.duplicate_detector.cache')
    def test_handle_redis_error(self, mock_cache, detector):
        """Test handling of Redis errors."""
        mock_cache.get.side_effect = Exception('Redis error')
        
        result = detector.is_duplicate(999)
        
        assert result is False


class TestDuplicateDetectorDisabled:
    """Tests for duplicate detector with Redis disabled."""
    
    def test_disabled_detector_returns_false(self):
        """Test that disabled detector always returns False."""
        detector = DuplicateDetector(use_redis=False)
        
        assert detector.is_duplicate(123) is False
        assert detector.mark_as_ingested(123) is False
