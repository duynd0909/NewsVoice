"""
Articles endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.article import Article
from app.models.source import Source
from app.api.v1.auth import get_current_user
from app.models.user import User
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()


class ArticleResponse(BaseModel):
    id: int
    title: str
    url: str
    summary: Optional[str]
    topic: Optional[str]
    published_at: Optional[datetime]
    source_id: int
    keywords: List[str] = []
    categories: List[str] = []
    
    class Config:
        from_attributes = True


class ArticleDetailResponse(ArticleResponse):
    full_text: Optional[str]


@router.get("/", response_model=List[ArticleResponse])
async def get_articles(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    topic: Optional[str] = None,
    source_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get articles with filtering"""
    query = db.query(Article)
    
    if topic:
        query = query.filter(Article.topic == topic)
    if source_id:
        query = query.filter(Article.source_id == source_id)
    
    articles = query.order_by(Article.published_at.desc()).offset(skip).limit(limit).all()
    return articles


@router.get("/feed", response_model=List[ArticleResponse])
async def get_personalized_feed(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get personalized news feed based on user subscriptions"""
    # Get user's subscribed sources
    subscribed_source_ids = current_user.subscriptions or []
    
    if not subscribed_source_ids:
        # If no subscriptions, return articles from default sources
        default_sources = db.query(Source).filter(Source.is_default == True).all()
        subscribed_source_ids = [s.id for s in default_sources]
    
    query = db.query(Article).filter(Article.source_id.in_(subscribed_source_ids))
    articles = query.order_by(Article.published_at.desc()).offset(skip).limit(limit).all()
    return articles


@router.get("/{article_id}", response_model=ArticleDetailResponse)
async def get_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific article by ID"""
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.get("/topics/list")
async def get_topics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of available topics/categories"""
    topics = db.query(Article.topic).distinct().filter(Article.topic.isnot(None)).all()
    return {"topics": [t[0] for t in topics]}

