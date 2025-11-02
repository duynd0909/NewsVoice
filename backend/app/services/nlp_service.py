"""
NLP service for content processing, summarization, and topic extraction
"""
from typing import Dict, Optional, List
from openai import OpenAI
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class NLPService:
    """Service for natural language processing tasks"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
    
    async def summarize_article(self, text: str, max_length: int = 200) -> str:
        """Summarize an article using AI"""
        if not self.client:
            # Fallback to simple truncation if no API key
            return text[:max_length] + "..." if len(text) > max_length else text
        
        try:
            response = self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that summarizes news articles concisely."
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize the following article in {max_length} words or less:\n\n{text[:4000]}"  # Limit input
                    }
                ],
                max_tokens=max_length,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error summarizing article: {str(e)}")
            return text[:max_length] + "..." if len(text) > max_length else text
    
    async def extract_topic(self, text: str) -> str:
        """Extract topic/category from article text"""
        if not self.client:
            return "general"
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",  # Use cheaper model for simple classification
                messages=[
                    {
                        "role": "system",
                        "content": "You are a classifier that categorizes news articles. Respond with only one of these categories: politics, tech, health, sports, business, entertainment, science, world."
                    },
                    {
                        "role": "user",
                        "content": f"Classify this article:\n\n{text[:1000]}"
                    }
                ],
                max_tokens=10,
                temperature=0.3
            )
            topic = response.choices[0].message.content.strip().lower()
            return topic if topic in ["politics", "tech", "health", "sports", "business", "entertainment", "science", "world"] else "general"
        except Exception as e:
            logger.error(f"Error extracting topic: {str(e)}")
            return "general"
    
    async def extract_keywords(self, text: str, num_keywords: int = 5) -> List[str]:
        """Extract keywords from article"""
        if not self.client:
            # Simple fallback: extract most common words
            words = text.lower().split()
            return list(set(words))[:num_keywords]
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": f"Extract {num_keywords} key terms or keywords from the article. Return only a comma-separated list."
                    },
                    {
                        "role": "user",
                        "content": f"{text[:1000]}"
                    }
                ],
                max_tokens=50,
                temperature=0.5
            )
            keywords_str = response.choices[0].message.content.strip()
            return [k.strip() for k in keywords_str.split(",")][:num_keywords]
        except Exception as e:
            logger.error(f"Error extracting keywords: {str(e)}")
            return []

