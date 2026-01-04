from rest_framework import serializers
from .models import Show


class ShowSerializer(serializers.ModelSerializer):
    """Serializer for TV Show model."""
    
    class Meta:
        model = Show
        fields = [
            'id',
            'partner_id',
            'title',
            'language',
            'runtime',
            'premiered',
            'genre',
            'status',
            'officialSite',
            'summary',
            'created_at',
            'updated_at',
            'synced_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'synced_at']
