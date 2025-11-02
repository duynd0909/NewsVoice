"""
Initialize database with default news sources
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import SessionLocal, engine, Base
from app.models.source import Source


def init_database():
    """Create tables and add default sources"""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if default sources already exist
        existing = db.query(Source).filter(Source.is_default == True).first()
        if existing:
            print("Default sources already exist")
            return
        
        # Add default news sources
        default_sources = [
            Source(
                name="Reuters",
                url="https://www.reuters.com",
                rss_link="https://www.reuters.com/tools/rss",
                language="en",
                is_default=True,
                is_active=True
            ),
            Source(
                name="BBC News",
                url="https://www.bbc.com/news",
                rss_link="http://feeds.bbci.co.uk/news/rss.xml",
                language="en",
                is_default=True,
                is_active=True
            ),
            Source(
                name="The Guardian",
                url="https://www.theguardian.com/international",
                rss_link="https://www.theguardian.com/world/rss",
                language="en",
                is_default=True,
                is_active=True
            ),
        ]
        
        for source in default_sources:
            db.add(source)
        
        db.commit()
        print(f"Added {len(default_sources)} default news sources")
    except Exception as e:
        print(f"Error initializing database: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_database()

