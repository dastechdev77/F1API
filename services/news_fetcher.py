import aiohttp
import asyncio
import feedparser
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import re
from urllib.parse import urljoin
import logging

from models.news import RawNewsItem

logger = logging.getLogger(__name__)

class F1NewsFetcher:
    """Service to fetch F1 news from various sources"""
    
    def __init__(self):
        self.f1_sources = {
            "formula1.com": "https://www.formula1.com/en/latest/all.xml",
            "autosport": "https://www.autosport.com/rss/f1/",
            "motorsport": "https://www.motorsport.com/rss/f1/",
            "planetf1": "https://www.planetf1.com/feed/",
            "gpblog": "https://www.gpblog.com/en/rss.xml"
        }
        
    async def fetch_latest_news(self, limit: int = 10, category: Optional[str] = None) -> List[RawNewsItem]:
        """
        Fetch latest F1 news from multiple sources
        
        Args:
            limit: Maximum number of articles to return
            category: Filter by category (not implemented yet)
            
        Returns:
            List of raw news items
        """
        all_articles = []
        
        # Fetch from all sources concurrently
        async with aiohttp.ClientSession() as session:
            tasks = []
            for source_name, url in self.f1_sources.items():
                task = self._fetch_from_source(session, source_name, url)
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"Error fetching news: {result}")
                    continue
                if result:
                    all_articles.extend(result)
        
        # Sort by published date (newest first) and limit results
        all_articles.sort(key=lambda x: self._parse_date(x.published_date), reverse=True)
        return all_articles[:limit]
    
    async def _fetch_from_source(self, session: aiohttp.ClientSession, source_name: str, url: str) -> List[RawNewsItem]:
        """
        Fetch news from a single RSS source
        
        Args:
            session: aiohttp session
            source_name: Name of the news source
            url: RSS feed URL
            
        Returns:
            List of raw news items from this source
        """
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            async with session.get(url, timeout=timeout) as response:
                if response.status != 200:
                    logger.warning(f"Failed to fetch from {source_name}: HTTP {response.status}")
                    return []
                
                content = await response.text()
                return self._parse_rss_feed(content, source_name)
                
        except asyncio.TimeoutError:
            logger.warning(f"Timeout fetching from {source_name}")
            return []
        except Exception as e:
            logger.error(f"Error fetching from {source_name}: {e}")
            return []
    
    def _parse_rss_feed(self, rss_content: str, source_name: str) -> List[RawNewsItem]:
        """
        Parse RSS feed content and extract news items
        
        Args:
            rss_content: Raw RSS XML content
            source_name: Name of the news source
            
        Returns:
            List of parsed raw news items
        """
        try:
            feed = feedparser.parse(rss_content)
            articles = []
            
            for entry in feed.entries:
                # Extract basic information
                title = entry.get('title', 'No title')
                description = entry.get('summary', entry.get('description', ''))
                url = entry.get('link', '')
                
                # Parse published date
                published_date = self._extract_published_date(entry)
                
                # Extract author
                author = entry.get('author', entry.get('dc:creator', ''))
                
                # Clean up description (remove HTML tags)
                description = self._clean_html(description)
                
                # Skip articles that don't seem F1-related
                if self._is_f1_related(title, description):
                    article = RawNewsItem(
                        title=title,
                        description=description,
                        url=url,
                        published_date=published_date,
                        author=author if author else None,
                        source=source_name
                    )
                    articles.append(article)
            
            return articles
            
        except Exception as e:
            logger.error(f"Error parsing RSS from {source_name}: {e}")
            return []
    
    def _extract_published_date(self, entry: Dict[str, Any]) -> str:
        """Extract and normalize published date from RSS entry"""
        date_fields = ['published', 'pubDate', 'updated', 'dc:date']
        
        for field in date_fields:
            if hasattr(entry, field):
                date_value = getattr(entry, field)
                if date_value:
                    try:
                        # Parse the date and convert to ISO format
                        if hasattr(entry, f"{field}_parsed"):
                            parsed_date = getattr(entry, f"{field}_parsed")
                            if parsed_date:
                                dt = datetime(*parsed_date[:6], tzinfo=timezone.utc)
                                return dt.isoformat()
                        # Fallback to string representation
                        return str(date_value)
                    except:
                        continue
        
        # Fallback to current time
        return datetime.now(timezone.utc).isoformat()
    
    def _parse_date(self, date_string: str) -> datetime:
        """Parse date string to datetime object for sorting"""
        try:
            # Try parsing ISO format first
            if 'T' in date_string:
                return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            # Fallback parsing
            return datetime.fromisoformat(date_string)
        except:
            # If parsing fails, return current time
            return datetime.now(timezone.utc)
    
    def _clean_html(self, text: str) -> str:
        """Remove HTML tags and clean up text"""
        if not text:
            return ""
        
        # Remove HTML tags
        clean = re.sub(r'<[^>]+>', '', text)
        # Clean up whitespace
        clean = re.sub(r'\s+', ' ', clean).strip()
        # Decode HTML entities
        clean = clean.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
        clean = clean.replace('&quot;', '"').replace('&#39;', "'")
        
        return clean
    
    def _is_f1_related(self, title: str, description: str) -> bool:
        """
        Check if article is F1-related based on title and description
        
        Args:
            title: Article title
            description: Article description
            
        Returns:
            True if article appears to be F1-related
        """
        f1_keywords = [
            'formula 1', 'formula one', 'f1', 'grand prix', 'gp',
            'hamilton', 'verstappen', 'leclerc', 'russell', 'norris',
            'mercedes', 'ferrari', 'red bull', 'mclaren', 'alpine',
            'aston martin', 'williams', 'alphatauri', 'alfa romeo',
            'haas', 'racing', 'driver', 'championship', 'qualifying',
            'practice', 'pole position', 'fastest lap', 'drs', 'fia'
        ]
        
        text_to_check = (title + ' ' + description).lower()
        
        # If it's from a dedicated F1 source, assume it's F1-related
        return any(keyword in text_to_check for keyword in f1_keywords)