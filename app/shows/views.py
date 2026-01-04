from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Show
from .serializers import ShowSerializer


class ShowViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for TV Shows.
    
    - List all shows
    - Retrieve a single show
    - Filter, search, and order shows
    """
    
    queryset = Show.objects.all()
    serializer_class = ShowSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'language', 'genre']
    ordering_fields = ['created_at', 'title', 'premiered']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get the 10 most recently added shows."""
        shows = Show.objects.all()[:10]
        serializer = self.get_serializer(shows, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get ingestion statistics."""
        from django.db.models import Count
        from datetime import timedelta
        from django.utils import timezone
        
        total = Show.objects.count()
        last_24h = Show.objects.filter(
            created_at__gte=timezone.now() - timedelta(hours=24)
        ).count()
        
        languages = Show.objects.values('language').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        return Response({
            'total_shows': total,
            'added_last_24h': last_24h,
            'top_languages': list(languages),
        })
