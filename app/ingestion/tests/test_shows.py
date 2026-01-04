"""
Tests for Show model and views.
"""
import pytest
from django.test import TestCase
from datetime import date
from rest_framework.test import APIClient
from app.shows.models import Show


@pytest.mark.django_db
class TestShowModel:
    """Tests for Show model."""
    
    def test_create_show(self):
        """Test creating a show."""
        show = Show.objects.create(
            partner_id=1,
            title='Test Show',
            language='English',
            runtime=60,
            premiered=date(2020, 1, 1),
        )
        
        assert show.partner_id == 1
        assert show.title == 'Test Show'
        assert show.synced_at is not None
    
    def test_show_unique_partner_id(self):
        """Test that partner_id is unique."""
        Show.objects.create(partner_id=1, title='Show 1')
        
        with pytest.raises(Exception):
            Show.objects.create(partner_id=1, title='Show 2')
    
    def test_show_str_representation(self):
        """Test string representation of show."""
        show = Show.objects.create(partner_id=1, title='Test Show')
        
        assert str(show) == 'Test Show (Partner ID: 1)'


@pytest.mark.django_db
class TestShowViewSet:
    """Tests for Show API viewset."""
    
    @pytest.fixture
    def client(self):
        """Create API client."""
        return APIClient()
    
    def test_list_shows(self, client):
        """Test listing all shows."""
        Show.objects.create(partner_id=1, title='Show 1')
        Show.objects.create(partner_id=2, title='Show 2')
        
        response = client.get('/api/shows/')
        
        assert response.status_code == 200
        assert len(response.data['results']) == 2
    
    def test_retrieve_show(self, client):
        """Test retrieving a single show."""
        show = Show.objects.create(partner_id=1, title='Test Show')
        
        response = client.get(f'/api/shows/{show.id}/')
        
        assert response.status_code == 200
        assert response.data['title'] == 'Test Show'
    
    def test_search_shows(self, client):
        """Test searching shows by title."""
        Show.objects.create(partner_id=1, title='Breaking Bad')
        Show.objects.create(partner_id=2, title='Game of Thrones')
        
        response = client.get('/api/shows/?search=Breaking')
        
        assert response.status_code == 200
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['title'] == 'Breaking Bad'
    
    def test_recent_shows(self, client):
        """Test getting recent shows endpoint."""
        for i in range(15):
            Show.objects.create(partner_id=i, title=f'Show {i}')
        
        response = client.get('/api/shows/recent/')
        
        assert response.status_code == 200
        assert len(response.data) <= 10
    
    def test_stats_endpoint(self, client):
        """Test statistics endpoint."""
        Show.objects.create(partner_id=1, title='Show 1', language='English')
        Show.objects.create(partner_id=2, title='Show 2', language='French')
        
        response = client.get('/api/shows/stats/')
        
        assert response.status_code == 200
        assert response.data['total_shows'] == 2
        assert 'top_languages' in response.data
