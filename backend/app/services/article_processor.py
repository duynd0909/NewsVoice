"""
Background service for processing articles (scraping, NLP, TTS)
"""
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.source import Source
from app.models.article import Article
from app.services.scraper_service import ScraperService
from app.services.nlp_service import NLPService
from app.services.tts_service import TTSService
import logging

logger = logging.getLogger(__name__)


class ArticleProcessor:
    """Process articles from sources"""
    
    def __init__(self):
        self.scraper = ScraperService()
        self.nlp = NLPService()
        self.tts = TTSService()
    
    async def process_source(self, source_id: int):
        """Process all articles from a source"""
        db = SessionLocal()
        try:
            source = db.query(Source).filter(Source.id == source_id).first()
            if not source or not source.is_active:
                return
            
            # Scrape articles
            logger.info(f"Scraping articles from source: {source.name}")
            articles_data = await self.scraper.scrape_source(source.url, source.rss_link)
            
            for article_data in articles_data:
                # Check if article already exists
                existing = db.query(Article).filter(Article.url == article_data.get("url")).first()
                if existing:
                    continue
                
                # Get full article content
                full_article = await self.scraper.scrape_article(article_data.get("url"))
                if not full_article:
                    continue
                
                # Extract topic and keywords
                text = full_article.get("text", "") or article_data.get("summary", "")
                topic = await self.nlp.extract_topic(text)
                keywords = await self.nlp.extract_keywords(text)
                
                # Summarize
                summary = await self.nlp.summarize_article(text, max_length=200)
                
                # Create article record
                article = Article(
                    title=article_data.get("title") or full_article.get("title", ""),
                    url=article_data.get("url"),
                    summary=summary,
                    full_text=full_article.get("text", ""),
                    topic=topic,
                    published_at=article_data.get("published_at") or full_article.get("published_date"),
                    source_id=source_id,
                    keywords=keywords,
                    categories=[]
                )
                db.add(article)
                db.commit()
                db.refresh(article)
                
                logger.info(f"Processed article: {article.title}")
                
                # Optionally generate audio in background
                # await self._generate_audio_for_article(article.id)
            
        except Exception as e:
            logger.error(f"Error processing source {source_id}: {str(e)}")
            db.rollback()
        finally:
            db.close()
    
    async def process_all_sources(self):
        """Process all active sources"""
        db = SessionLocal()
        try:
            sources = db.query(Source).filter(Source.is_active == True).all()
            for source in sources:
                await self.process_source(source.id)
        finally:
            db.close()
    
    async def _generate_audio_for_article(self, article_id: int):
        """Generate audio for an article"""
        db = SessionLocal()
        try:
            article = db.query(Article).filter(Article.id == article_id).first()
            if not article:
                return
            
            # Check if audio already exists
            from app.models.audio_file import AudioFile
            existing = db.query(AudioFile).filter(AudioFile.article_id == article_id).first()
            if existing:
                return
            
            # Generate audio
            text = article.full_text or article.summary or article.title
            audio_result = await self.tts.generate_audio(text=text[:4000])
            
            if audio_result:
                audio_file = AudioFile(
                    article_id=article_id,
                    tts_url=audio_result["url"],
                    voice="alloy",
                    language="en",
                    duration=audio_result.get("duration"),
                    file_size=audio_result.get("file_size")
                )
                db.add(audio_file)
                db.commit()
        except Exception as e:
            logger.error(f"Error generating audio for article {article_id}: {str(e)}")
        finally:
            db.close()

