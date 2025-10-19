# F1 News API

A FastAPI-based service that fetches the latest Formula 1 news from multiple sources and presents it in a clean, human-readable format.

## Features

- 🏎️ **Multi-source news aggregation**: Fetches F1 news from Formula1.com, Autosport, Motorsport.com, PlanetF1, and GPBlog
- 📰 **Human-readable formatting**: Clean titles, summaries, and smart categorization
- ⚡ **Fast API responses**: Concurrent fetching from multiple sources
- 📊 **Smart categorization**: Automatically categorizes news (race results, qualifying, driver news, etc.)
- 🏷️ **Intelligent tagging**: Extracts relevant drivers, teams, and race information
- ⏱️ **Reading time estimation**: Estimates how long each article takes to read
- 🕐 **Relative timestamps**: Shows "2 hours ago" instead of raw timestamps

## API Endpoints

### `GET /`
Returns API information and available endpoints.

### `GET /health`
Health check endpoint.

### `GET /news`
Get latest F1 news articles.

**Query Parameters:**
- `limit` (int, optional): Number of articles to return (default: 10, max: 50)
- `category` (str, optional): Filter by category

**Example Response:**
```json
{
  "articles": [
    {
      "title": "Verstappen Dominates Brazilian Grand Prix",
      "summary": "Max Verstappen secured his third consecutive victory...",
      "url": "https://example.com/article",
      "published_date": "2 hours ago",
      "author": "John Smith",
      "source": "formula1.com",
      "category": "race_results",
      "tags": ["Verstappen", "Red Bull", "Race"],
      "reading_time_minutes": 3
    }
  ],
  "total_count": 10,
  "fetched_at": "2023-11-15T10:30:00Z",
  "source": "Multiple F1 news sources"
}
```

### `GET /news/summary`
Get a brief summary of the latest F1 news.

**Query Parameters:**
- `limit` (int, optional): Number of articles to summarize (default: 5, max: 10)

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Clone or download the project files**
   ```bash
   cd /opt/Development/Python/API
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv f1-news-env
   source f1-news-env/bin/activate  # On Windows: f1-news-env\\Scripts\\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the API**
   ```bash
   python main.py
   ```

   Or with uvicorn directly:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

5. **Access the API**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

## Usage Examples

### Get latest F1 news
```bash
curl http://localhost:8000/news
```

### Get 5 latest articles
```bash
curl http://localhost:8000/news?limit=5
```

### Get news summary
```bash
curl http://localhost:8000/news/summary
```

### Using Python requests
```python
import requests

# Get latest news
response = requests.get("http://localhost:8000/news")
news_data = response.json()

for article in news_data["articles"]:
    print(f"Title: {article['title']}")
    print(f"Summary: {article['summary']}")
    print(f"Published: {article['published_date']}")
    print("---")
```

## Project Structure

```
/opt/Development/Python/API/
├── main.py                 # FastAPI application and routes
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── models/
│   └── news.py           # Data models (NewsArticle, NewsResponse, etc.)
└── services/
    ├── news_fetcher.py   # Service to fetch news from RSS feeds
    └── news_formatter.py # Service to format and clean news data
```

## News Sources

The API fetches news from these reliable F1 sources:
- Formula1.com (official)
- Autosport
- Motorsport.com
- PlanetF1
- GPBlog

## Configuration

The API is configured with sensible defaults:
- **Port**: 8000
- **Host**: 0.0.0.0 (accessible from all interfaces)
- **CORS**: Enabled for web browser access
- **Timeout**: 10 seconds per news source
- **Default limit**: 10 articles
- **Maximum limit**: 50 articles

## Error Handling

The API includes robust error handling:
- Individual source failures don't break the entire request
- Timeouts are handled gracefully
- Invalid RSS feeds are skipped
- Empty responses return appropriate messages

## Development

To modify the API:

1. **Add new news sources**: Edit `services/news_fetcher.py` and add URLs to `self.f1_sources`
2. **Modify formatting**: Update `services/news_formatter.py`
3. **Add new endpoints**: Edit `main.py`
4. **Change data models**: Update `models/news.py`

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure you're in the correct directory and have activated your virtual environment
2. **Network timeouts**: Some news sources may be slow - this is handled automatically
3. **Port already in use**: Change the port in `main.py` or kill the process using port 8000

### Logs

The API logs important information. To see detailed logs, run with:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --log-level debug
```

## License

This project is for educational and personal use. Please respect the terms of service of the news sources being aggregated.