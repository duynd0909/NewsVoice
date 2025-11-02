"""
Script to scrape articles from all sources
Run this as a cron job or scheduled task
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.article_processor import ArticleProcessor


async def main():
    """Main function to process all sources"""
    processor = ArticleProcessor()
    await processor.process_all_sources()
    print("Article processing completed")


if __name__ == "__main__":
    asyncio.run(main())

