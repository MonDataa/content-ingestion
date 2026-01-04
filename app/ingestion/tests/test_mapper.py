"""
Tests for mapper service.
"""
import pytest
from datetime import date
from app.ingestion.services.validator import TVMazeShowSchema
from app.ingestion.services.mapper import ShowMapper


class TestShowMapper:
    """Tests for Show model mapper."""
    
    def test_map_single_show(self):
        """Test mapping a single validated show to model dict."""
        validated_show = TVMazeShowSchema(
            id=1,
            name='Test Show',
            language='English',
            runtime=60,
            premiered='2020-01-01',
            genre='Drama,Comedy',
            status='Running',
            officialSite='http://example.com',
            summary='Test summary'
        )
        
        result = ShowMapper.to_model_dict(validated_show)
        
        assert result['partner_id'] == 1
        assert result['title'] == 'Test Show'
        assert result['language'] == 'English'
        assert result['runtime'] == 60
        assert result['premiered'] == date(2020, 1, 1)
        assert result['genre'] == 'Drama,Comedy'
    
    def test_map_multiple_shows(self):
        """Test mapping multiple validated shows."""
        shows = [
            TVMazeShowSchema(id=1, name='Show 1'),
            TVMazeShowSchema(id=2, name='Show 2'),
            TVMazeShowSchema(id=3, name='Show 3'),
        ]
        
        results = ShowMapper.map_validated_shows(shows)
        
        assert len(results) == 3
        assert results[0]['partner_id'] == 1
        assert results[1]['partner_id'] == 2
        assert results[2]['partner_id'] == 3
    
    def test_map_show_with_null_fields(self):
        """Test mapping show with null optional fields."""
        validated_show = TVMazeShowSchema(
            id=1,
            name='Minimal Show',
        )
        
        result = ShowMapper.to_model_dict(validated_show)
        
        assert result['partner_id'] == 1
        assert result['title'] == 'Minimal Show'
        assert result['language'] is None
        assert result['runtime'] is None
