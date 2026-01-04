"""
Tests for validator service.
"""
import pytest
from datetime import date
from app.ingestion.services.validator import validate_tvmaze_show


class TestValidateTVMazeShow:
    """Tests for TVMaze show validation."""
    
    def test_valid_show(self):
        """Test validation of a valid show."""
        raw_data = {
            'id': 1,
            'name': 'Under the Dome',
            'language': 'English',
            'runtime': 60,
            'premiered': '2013-06-24',
            'genres': ['Drama', 'Science-Fiction'],
            'status': 'Ended',
            'officialSite': 'http://www.underdthedome.com',
            'summary': '<p>Summary</p>'
        }
        
        result = validate_tvmaze_show(raw_data)
        
        assert result.is_valid
        assert result.data.id == 1
        assert result.data.name == 'Under the Dome'
        assert result.data.language == 'English'
        assert result.data.runtime == 60
        assert result.data.premiered == date(2013, 6, 24)
    
    def test_show_with_missing_optional_fields(self):
        """Test validation of show with minimal required fields."""
        raw_data = {
            'id': 2,
            'name': 'Game of Thrones',
        }
        
        result = validate_tvmaze_show(raw_data)
        
        assert result.is_valid
        assert result.data.id == 2
        assert result.data.name == 'Game of Thrones'
        assert result.data.language is None
    
    def test_invalid_show_missing_id(self):
        """Test validation fails when required ID is missing."""
        raw_data = {
            'name': 'Game of Thrones',
        }
        
        result = validate_tvmaze_show(raw_data)
        
        assert not result.is_valid
        assert result.errors
    
    def test_genre_conversion(self):
        """Test that genres are converted to comma-separated string."""
        raw_data = {
            'id': 3,
            'name': 'Breaking Bad',
            'genres': ['Drama', 'Crime', 'Thriller']
        }
        
        result = validate_tvmaze_show(raw_data)
        
        assert result.is_valid
        assert result.data.genre == 'Drama,Crime,Thriller'
    
    def test_empty_genre_list(self):
        """Test handling of empty genre list."""
        raw_data = {
            'id': 4,
            'name': 'Show',
            'genres': []
        }
        
        result = validate_tvmaze_show(raw_data)
        
        assert result.is_valid
        assert result.data.genre is None
    
    def test_summary_html_removal(self):
        """Test that HTML tags are removed from summary."""
        raw_data = {
            'id': 5,
            'name': 'Test Show',
            'summary': '<p>This is <strong>bold</strong> text</p>'
        }
        
        result = validate_tvmaze_show(raw_data)
        
        assert result.is_valid
        assert '<' not in result.data.summary
        assert '>' not in result.data.summary
