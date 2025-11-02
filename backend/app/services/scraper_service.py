"""
Web scraper and RSS feed collector service
"""
import httpx
import feedparser
from bs4 import BeautifulSoup
from newspaper import Article as NewspaperArticle
from typing import List, Dict, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class ScraperService:
    """Service for scraping news articles from websites and RSS feeds"""
    
    @staticmethod
    async def scrape_rss_feed(rss_url: str) -> List[Dict]:
        """Scrape articles from an RSS feed"""
        try:
            feed = feedparser.parse(rss_url)
            articles = []
            
            for entry in feed.entries[:20]:  # Limit to 20 articles per feed
                article_data = {
                    "title": entry.get("title", ""),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", ""),
                    "published_at": entry.get("published_parsed"),
                    "author": entry.get("author", ""),
                }
                articles.append(article_data)
            
            return articles
        except Exception as e:
            logger.error(f"Error scraping RSS feed {rss_url}: {str(e)}")
            return []
    
    @staticmethod
    async def scrape_article(url: str) -> Optional[Dict]:
        """Scrape a single article using newspaper3k"""
        try:
            article = NewspaperArticle(url)
            article.download()
            article.parse()
            
            return {
                "title": article.title or "",
                "text": article.text or "",
                "summary": "",  # Will be filled by NLP service
                "authors": article.authors or [],
                "published_date": article.publish_date,
                "top_image": article.top_image,
                "images": article.images,
                "keywords": article.keywords or [],
            }
        except Exception as e:
            logger.error(f"Error scraping article {url}: {str(e)}")
            # Fallback to BeautifulSoup
            return await ScraperService._scrape_with_beautifulsoup(url)
    
    @staticmethod
    async def _scrape_with_beautifulsoup(url: str) -> Optional[Dict]:
        """Fallback scraper using BeautifulSoup"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0)
                response.raise_for_status()
                
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Extract title
            title = ""
            if soup.title:
                title = soup.title.string or ""
            elif soup.find("h1"):
                title = soup.find("h1").get_text()
            
            # Extract main content
            main_content = soup.find("main") or soup.find("article") or soup.find("div", class_="content")
            if main_content:
                text = main_content.get_text(separator=" ", strip=True)
            else:
                text = soup.get_text(separator=" ", strip=True)
            
            return {
                "title": title,
                "text": text,
                "summary": "",
                "authors": [],
                "published_date": None,
                "top_image": None,
                "images": [],
                "keywords": [],
            }
        except Exception as e:
            logger.error(f"Error scraping with BeautifulSoup {url}: {str(e)}")
            return None
    
    @staticmethod
    async def scrape_source(url: str, rss_url: Optional[str] = None) -> List[Dict]:
        """Scrape articles from a news source"""
        articles = []
        
        # Try RSS feed first
        if rss_url:
            articles = await ScraperService.scrape_rss_feed(rss_url)
        
        # If RSS fails or no RSS URL, try scraping the main page
        if not articles:
            # This would need more sophisticated logic to find article links
            # For now, return empty list
            logger.warning(f"No articles found for source: {url}")
        
        return articles

