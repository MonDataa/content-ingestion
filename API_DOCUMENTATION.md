"""
API documentation and examples.
"""

# ============================================================================
# PARTNER CONTENT INGESTION - API ENDPOINTS DOCUMENTATION
# ============================================================================

API_BASE_URL = "http://localhost:8000/api"

# ============================================================================
# 1. LIST ALL SHOWS
# ============================================================================

"""
GET /api/shows/

Description: Retrieve a paginated list of all TV shows.

Parameters:
  - page (int, optional): Page number (default: 1)
  - search (string, optional): Search in title, language, genre
  - ordering (string, optional): Sort field (prefix with - for descending)

Examples:

  # Get first page
  GET /api/shows/

  # Search for Breaking Bad
  GET /api/shows/?search=Breaking

  # Get French shows
  GET /api/shows/?search=French

  # Sort by newest first
  GET /api/shows/?ordering=-created_at

  # Search + sort + pagination
  GET /api/shows/?search=Drama&ordering=-premiered&page=2

Response:
{
  "count": 254,
  "next": "http://localhost:8000/api/shows/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "partner_id": 1,
      "title": "Under the Dome",
      "language": "English",
      "runtime": 60,
      "premiered": "2013-06-24",
      "genre": "Drama,Science-Fiction",
      "status": "Ended",
      "officialSite": "http://www.underthedome.com",
      "summary": "Summary...",
      "created_at": "2025-01-03T10:00:00Z",
      "updated_at": "2025-01-03T10:00:00Z",
      "synced_at": "2025-01-03T09:55:00Z"
    },
    ...
  ]
}
"""

# ============================================================================
# 2. RETRIEVE A SINGLE SHOW
# ============================================================================

"""
GET /api/shows/{id}/

Description: Get details of a specific show by ID.

Parameters:
  - id (int, required): Show primary key

Example:
  GET /api/shows/1/

Response:
{
  "id": 1,
  "partner_id": 1,
  "title": "Under the Dome",
  "language": "English",
  "runtime": 60,
  "premiered": "2013-06-24",
  "genre": "Drama,Science-Fiction",
  "status": "Ended",
  "officialSite": "http://www.underthedome.com",
  "summary": "Summary...",
  "created_at": "2025-01-03T10:00:00Z",
  "updated_at": "2025-01-03T10:00:00Z",
  "synced_at": "2025-01-03T09:55:00Z"
}
"""

# ============================================================================
# 3. GET RECENT SHOWS
# ============================================================================

"""
GET /api/shows/recent/

Description: Get the 10 most recently added shows.

Parameters: None

Example:
  GET /api/shows/recent/

Response:
[
  {
    "id": 254,
    "partner_id": 254,
    "title": "Show Added Today",
    "language": "English",
    ...
  },
  ...
]
"""

# ============================================================================
# 4. GET STATISTICS
# ============================================================================

"""
GET /api/shows/stats/

Description: Get ingestion statistics and overview.

Parameters: None

Example:
  GET /api/shows/stats/

Response:
{
  "total_shows": 254,
  "added_last_24h": 15,
  "top_languages": [
    {
      "language": "English",
      "count": 180
    },
    {
      "language": "French",
      "count": 35
    },
    {
      "language": "German",
      "count": 20
    },
    {
      "language": "Spanish",
      "count": 12
    },
    {
      "language": "Italian",
      "count": 7
    }
  ]
}
"""

# ============================================================================
# CURL EXAMPLES
# ============================================================================

"""
# List all shows
curl -X GET http://localhost:8000/api/shows/

# Search for "Breaking Bad"
curl -X GET "http://localhost:8000/api/shows/?search=Breaking"

# Get shows by language (French)
curl -X GET "http://localhost:8000/api/shows/?search=French"

# Sort by premiere date (most recent first)
curl -X GET "http://localhost:8000/api/shows/?ordering=-premiered"

# Get second page
curl -X GET "http://localhost:8000/api/shows/?page=2"

# Get a specific show
curl -X GET http://localhost:8000/api/shows/1/

# Get recent shows
curl -X GET http://localhost:8000/api/shows/recent/

# Get statistics
curl -X GET http://localhost:8000/api/shows/stats/

# Pretty-printed JSON (requires jq)
curl -s http://localhost:8000/api/shows/stats/ | jq '.'
"""

# ============================================================================
# PYTHON REQUESTS EXAMPLES
# ============================================================================

"""
import requests

BASE_URL = 'http://localhost:8000/api'

# Get all shows
response = requests.get(f'{BASE_URL}/shows/')
shows = response.json()

# Search for shows
response = requests.get(f'{BASE_URL}/shows/', params={'search': 'Breaking'})
results = response.json()['results']

# Get statistics
response = requests.get(f'{BASE_URL}/shows/stats/')
stats = response.json()
print(f"Total shows: {stats['total_shows']}")
print(f"Added last 24h: {stats['added_last_24h']}")

# Get specific show
response = requests.get(f'{BASE_URL}/shows/1/')
show = response.json()

# Paginate through all shows
page = 1
all_shows = []
while True:
    response = requests.get(f'{BASE_URL}/shows/', params={'page': page})
    data = response.json()
    all_shows.extend(data['results'])
    if data['next'] is None:
        break
    page += 1
"""

# ============================================================================
# ERROR RESPONSES
# ============================================================================

"""
404 Not Found:
{
  "detail": "Not found."
}

400 Bad Request:
{
  "error": "Invalid request parameters"
}

500 Internal Server Error:
{
  "detail": "Internal server error"
}
"""
