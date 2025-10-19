import re
from typing import List, Optional
from datetime import datetime, timezone
import math

from models.news import RawNewsItem, NewsArticle

class NewsFormatter:
    """Service to format raw news data into human-readable format"""
    
    def __init__(self):
        self.category_keywords = {
            "race_results": ["race", "results", "winner", "podium", "championship", "points"],
            "qualifying": ["qualifying", "pole position", "q1", "q2", "q3", "grid"],
            "practice": ["practice", "fp1", "fp2", "fp3", "free practice"],
            "driver_news": ["hamilton", "verstappen", "leclerc", "russell", "norris", "driver"],
            "team_news": ["mercedes", "ferrari", "red bull", "mclaren", "team", "constructor"],
            "technical": ["regulation", "technical", "fia", "steward", "penalty"],
            "transfer": ["contract", "sign", "join", "leave", "transfer", "move"]
        }
    
    def format_article(self, raw_article: RawNewsItem) -> NewsArticle:
        """
        Convert raw news item to formatted, human-readable news article
        
        Args:
            raw_article: Raw news item from fetcher
            
        Returns:
            Formatted news article
        """
        # Create a clean, human-readable title
        title = self._format_title(raw_article.title)
        
        # Generate a concise summary from description
        summary = self._generate_summary(raw_article.description, raw_article.title)
        
        # Format the published date
        formatted_date = self._format_date(raw_article.published_date)
        
        # Categorize the article
        category = self._categorize_article(raw_article.title, raw_article.description)
        
        # Extract relevant tags
        tags = self._extract_tags(raw_article.title, raw_article.description)
        
        # Estimate reading time
        reading_time = self._estimate_reading_time(raw_article.description)
        
        return NewsArticle(
            title=title,
            summary=summary,
            content=raw_article.description,  # Use description as content for now
            url=raw_article.url,
            published_date=formatted_date,
            author=raw_article.author,
            source=raw_article.source,
            category=category,
            tags=tags,
            reading_time_minutes=reading_time
        )
    
    def create_summary(self, articles: List[NewsArticle]) -> str:
        """
        Create a brief summary of multiple news articles
        
        Args:
            articles: List of formatted news articles
            
        Returns:
            Human-readable summary of the news
        """
        if not articles:
            return "No F1 news available at this time."
        
        # Group articles by category
        categorized = {}
        for article in articles:
            category = article.category or "general"
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(article)
        
        summary_parts = [f"Latest F1 News Summary ({len(articles)} articles):\\n"]
        
        # Prioritize categories
        category_priority = ["race_results", "qualifying", "driver_news", "team_news", "technical", "transfer"]
        
        for category in category_priority:
            if category in categorized:
                articles_in_category = categorized[category]
                category_name = self._format_category_name(category)
                
                summary_parts.append(f"\\n📰 {category_name}:")
                for article in articles_in_category[:3]:  # Limit to 3 articles per category
                    summary_parts.append(f"  • {article.title}")
                    if len(articles_in_category) > 3:
                        summary_parts.append(f"  ... and {len(articles_in_category) - 3} more")
        
        # Add general articles if any
        if "general" in categorized:
            general_articles = categorized["general"]
            summary_parts.append(f"\\n📋 Other News:")
            for article in general_articles[:2]:
                summary_parts.append(f"  • {article.title}")
        
        return "\\n".join(summary_parts)
    
    def _format_title(self, title: str) -> str:
        """Format and clean article title"""
        if not title:
            return "Untitled Article"
        
        # Remove common prefixes and suffixes
        title = re.sub(r'^(F1|Formula 1|Formula One)\\s*[:|\\-]\\s*', '', title, flags=re.IGNORECASE)
        title = re.sub(r'\\s*\\|\\s*.*$', '', title)  # Remove site names after |
        
        # Clean up whitespace and formatting
        title = re.sub(r'\\s+', ' ', title).strip()
        
        # Ensure proper capitalization
        if title.isupper():
            title = title.title()
        
        return title
    
    def _generate_summary(self, description: str, title: str) -> str:
        """Generate a concise summary from description and title"""
        if not description:
            return title[:200] + "..." if len(title) > 200 else title
        
        # Clean the description
        clean_desc = re.sub(r'\\s+', ' ', description).strip()
        
        # Extract the first few sentences (up to 3)
        sentences = re.split(r'[.!?]+', clean_desc)
        summary_sentences = []
        
        for sentence in sentences[:3]:
            sentence = sentence.strip()
            if len(sentence) > 10:  # Only include substantial sentences
                summary_sentences.append(sentence)
        
        summary = '. '.join(summary_sentences)
        if summary and not summary.endswith('.'):
            summary += '.'
        
        # Limit summary length
        if len(summary) > 300:
            summary = summary[:300] + "..."
        
        return summary if summary else title
    
    def _format_date(self, date_string: str) -> str:
        """Format date string to human-readable format"""
        try:
            # Parse the date
            if 'T' in date_string:
                dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            else:
                dt = datetime.fromisoformat(date_string)
            
            # Format to human-readable format
            now = datetime.now(timezone.utc)
            diff = now - dt
            
            if diff.days == 0:
                if diff.seconds < 3600:
                    minutes = diff.seconds // 60
                    return f"{minutes} minutes ago" if minutes > 1 else "1 minute ago"
                else:
                    hours = diff.seconds // 3600
                    return f"{hours} hours ago" if hours > 1 else "1 hour ago"
            elif diff.days == 1:
                return "1 day ago"
            elif diff.days < 7:
                return f"{diff.days} days ago"
            else:
                return dt.strftime("%B %d, %Y")
                
        except Exception:
            return date_string
    
    def _categorize_article(self, title: str, description: str) -> Optional[str]:
        """Categorize article based on content"""
        text_to_check = (title + ' ' + description).lower()
        
        for category, keywords in self.category_keywords.items():
            if any(keyword in text_to_check for keyword in keywords):
                return category
        
        return "general"
    
    def _extract_tags(self, title: str, description: str) -> List[str]:
        """Extract relevant tags from article content"""
        text_to_check = (title + ' ' + description).lower()
        tags = []
        
        # Driver names
        drivers = [
            "hamilton", "verstappen", "leclerc", "russell", "norris",
            "sainz", "perez", "alonso", "ocon", "gasly", "tsunoda",
            "albon", "sargeant", "stroll", "hulkenberg", "magnussen",
            "bottas", "zhou", "de vries", "piastri"
        ]
        
        # Team names
        teams = [
            "mercedes", "ferrari", "red bull", "mclaren", "alpine",
            "aston martin", "williams", "alphatauri", "alfa romeo", "haas"
        ]
        
        # Check for drivers
        for driver in drivers:
            if driver in text_to_check:
                tags.append(driver.title())
        
        # Check for teams
        for team in teams:
            if team in text_to_check:
                tags.append(team.title())
        
        # Add race-specific tags
        if any(word in text_to_check for word in ["qualifying", "pole", "q1", "q2", "q3"]):
            tags.append("Qualifying")
        
        if any(word in text_to_check for word in ["race", "grand prix", "gp"]):
            tags.append("Race")
        
        if any(word in text_to_check for word in ["practice", "fp1", "fp2", "fp3"]):
            tags.append("Practice")
        
        return list(set(tags))  # Remove duplicates
    
    def _estimate_reading_time(self, text: str) -> int:
        """Estimate reading time in minutes based on word count"""
        if not text:
            return 1
        
        word_count = len(text.split())
        # Average reading speed is about 200-250 words per minute
        reading_time = math.ceil(word_count / 225)
        return max(1, reading_time)  # Minimum 1 minute
    
    def _format_category_name(self, category: str) -> str:
        """Convert category key to human-readable name"""
        category_names = {
            "race_results": "Race Results",
            "qualifying": "Qualifying News",
            "practice": "Practice Sessions",
            "driver_news": "Driver Updates",
            "team_news": "Team News",
            "technical": "Technical & Regulations",
            "transfer": "Transfers & Contracts",
            "general": "General F1 News"
        }
        return category_names.get(category, category.title().replace('_', ' '))