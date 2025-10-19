from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime

class NewsArticle(BaseModel):
    """Model for a single news article"""
    title: str
    summary: str
    content: Optional[str] = None
    url: str
    published_date: str
    author: Optional[str] = None
    source: str
    category: Optional[str] = None
    tags: List[str] = []
    image_url: Optional[str] = None
    reading_time_minutes: Optional[int] = None

class NewsResponse(BaseModel):
    """Model for API response containing multiple news articles"""
    articles: List[NewsArticle]
    total_count: int
    fetched_at: str
    source: str

class RawNewsItem(BaseModel):
    """Model for raw news data before formatting"""
    title: str
    description: Optional[str] = None
    content: Optional[str] = None
    url: str
    published_date: str
    author: Optional[str] = None
    source: str