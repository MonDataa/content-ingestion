"""
Fixture data for testing and initial setup.
"""
import json
from datetime import date

# Sample TVMaze API response format
SAMPLE_TVMAZE_SHOWS = [
    {
        "id": 1,
        "url": "https://www.tvmaze.com/shows/1/under-the-dome",
        "name": "Under the Dome",
        "type": "Scripted",
        "language": "English",
        "genres": ["Drama", "Science-Fiction", "Thriller"],
        "status": "Ended",
        "runtime": 60,
        "premiered": "2013-06-24",
        "officialSite": "http://www.underdthedome.com",
        "summary": "<p>Just after its glorious opening under the lights of the main stop of the show, a massive transparent dome descends upon the city of Chester's Mill, Maine.</p>",
    },
    {
        "id": 2,
        "url": "https://www.tvmaze.com/shows/2/game-of-thrones",
        "name": "Game of Thrones",
        "type": "Scripted",
        "language": "English",
        "genres": ["Drama", "Fantasy"],
        "status": "Ended",
        "runtime": 56,
        "premiered": "2011-04-17",
        "officialSite": "http://www.hbo.com/game-of-thrones",
        "summary": "<p>Seven noble families fight for control of the mythical land of Westeros.</p>",
    },
    {
        "id": 3,
        "url": "https://www.tvmaze.com/shows/3/breaking-bad",
        "name": "Breaking Bad",
        "type": "Scripted",
        "language": "English",
        "genres": ["Drama", "Crime", "Thriller"],
        "status": "Ended",
        "runtime": 47,
        "premiered": "2008-01-20",
        "officialSite": "http://www.amctv.com/shows/breaking-bad",
        "summary": "<p>A struggling high school teacher takes a job with a drug dealer.</p>",
    },
]

def load_sample_shows():
    """Load sample shows as JSON."""
    return json.dumps(SAMPLE_TVMAZE_SHOWS, indent=2)
