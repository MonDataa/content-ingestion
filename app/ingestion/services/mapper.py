"""
Mapper for converting TVMaze show data to Django Show model.
"""
from datetime import datetime
from app.shows.models import Show
from .validator import TVMazeShowSchema


class ShowMapper:
    """Maps TVMaze schema to Django Show model."""
    
    @staticmethod
    def to_model_dict(validated_show: TVMazeShowSchema) -> dict:
        """
        Convert validated TVMaze show to Show model dict.
        
        Args:
            validated_show: TVMazeShowSchema instance
            
        Returns:
            Dictionary ready for Show model creation
        """
        return {
            'partner_id': validated_show.id,
            'title': validated_show.name,
            'language': validated_show.language,
            'runtime': validated_show.runtime,
            'premiered': validated_show.premiered,
            'genre': validated_show.genre,
            'status': validated_show.status,
            'officialSite': validated_show.officialSite,
            'summary': validated_show.summary,
        }
    
    @staticmethod
    def map_validated_shows(validated_shows: list[TVMazeShowSchema]) -> list[dict]:
        """
        Map multiple validated shows to model dicts.
        
        Args:
            validated_shows: List of TVMazeShowSchema instances
            
        Returns:
            List of dictionaries ready for bulk_create
        """
        return [ShowMapper.to_model_dict(show) for show in validated_shows]
