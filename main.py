from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List, Dict, Any, Optional
import uvicorn

from services.news_fetcher import F1NewsFetcher
from services.news_formatter import NewsFormatter
from models.news import NewsArticle, NewsResponse

app = FastAPI(
    title="F1 News API",
    description="API that fetches and serves up-to-date Formula 1 news in human-readable format",
    version="1.0.0"
)

# Enable CORS for web browsers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
news_fetcher = F1NewsFetcher()
news_formatter = NewsFormatter()

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "F1 News API",
        "description": "Get the latest Formula 1 news in human-readable format",
        "endpoints": {
            "/news": "Get latest F1 news articles",
            "/news/summary": "Get a brief summary of latest F1 news",
            "/health": "API health check"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "F1 News API"
    }

@app.get("/news", response_model=NewsResponse)
async def get_f1_news(limit: int = 10, category: Optional[str] = None):
    """
    Get latest F1 news articles
    
    Args:
        limit: Number of articles to return (default: 10, max: 50)
        category: Filter by category (optional)
    """
    try:
        if limit > 50:
            limit = 50
        
        # Fetch raw news data
        raw_news = await news_fetcher.fetch_latest_news(limit=limit, category=category)
        
        # Format news for human readability
        formatted_articles = []
        for article in raw_news:
            formatted_article = news_formatter.format_article(article)
            formatted_articles.append(formatted_article)
        
        return NewsResponse(
            articles=formatted_articles,
            total_count=len(formatted_articles),
            fetched_at=datetime.now().isoformat(),
            source="Multiple F1 news sources"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch F1 news: {str(e)}")

@app.get("/news/summary")
async def get_f1_news_summary(limit: int = 5):
    """
    Get a brief summary of the latest F1 news
    
    Args:
        limit: Number of articles to summarize (default: 5, max: 10)
    """
    try:
        if limit > 10:
            limit = 10
            
        # Fetch and format news
        raw_news = await news_fetcher.fetch_latest_news(limit=limit)
        formatted_articles = [news_formatter.format_article(article) for article in raw_news]
        
        # Create summary
        summary = news_formatter.create_summary(formatted_articles)
        
        return {
            "summary": summary,
            "article_count": len(formatted_articles),
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate news summary: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)