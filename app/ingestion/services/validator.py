from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from datetime import date


class TVMazeShowSchema(BaseModel):
    """Pydantic schema for TVMaze API response."""
    
    id: int = Field(..., alias='id')
    name: str = Field(..., alias='name')
    language: Optional[str] = Field(None, alias='language')
    runtime: Optional[int] = Field(None, alias='runtime')
    premiered: Optional[date] = Field(None, alias='premiered')
    genre: Optional[str] = Field(None, alias='genres')
    status: Optional[str] = Field(None, alias='status')
    officialSite: Optional[str] = Field(None, alias='officialSite')
    summary: Optional[str] = Field(None, alias='summary')
    
    model_config = ConfigDict(populate_by_name=True, arbitrary_types_allowed=True)
    
    @field_validator('genre', mode='before')
    def validate_genre(cls, v):
        """Convert genre list to comma-separated string."""
        if isinstance(v, list):
            return ','.join(v) if v else None
        return v
    
    @field_validator('summary', mode='before')
    def clean_summary(cls, v):
        """Remove HTML tags from summary."""
        if v:
            import re
            clean = re.compile('<.*?>')
            return re.sub(clean, '', v)
        return v


class ShowValidationResult:
    """Result of show validation."""
    
    def __init__(self, is_valid: bool, data: Optional[TVMazeShowSchema] = None, errors: Optional[dict] = None):
        self.is_valid = is_valid
        self.data = data
        self.errors = errors or {}


def validate_tvmaze_show(raw_data: dict) -> ShowValidationResult:
    """
    Validate raw TVMaze API data against schema.
    
    Args:
        raw_data: Raw JSON data from TVMaze API
        
    Returns:
        ShowValidationResult with validation status and data/errors
    """
    try:
        validated_data = TVMazeShowSchema(**raw_data)
        return ShowValidationResult(is_valid=True, data=validated_data)
    except Exception as e:
        return ShowValidationResult(
            is_valid=False,
            errors={'validation_error': str(e)}
        )
