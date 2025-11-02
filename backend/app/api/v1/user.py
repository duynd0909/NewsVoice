"""
User preferences and history endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.user_history import UserHistory
from app.models.article import Article
from app.api.v1.auth import get_current_user
from app.models.user import User
from pydantic import BaseModel

router = APIRouter()


class UserPreferences(BaseModel):
    preferences: dict = {}
    subscriptions: List[int] = []


class HistoryResponse(BaseModel):
    id: int
    article_id: int
    progress: float
    liked: bool
    completed: bool
    article: dict
    
    class Config:
        from_attributes = True


@router.get("/preferences")
async def get_preferences(
    current_user: User = Depends(get_current_user)
):
    """Get user preferences"""
    return {
        "preferences": current_user.preferences or {},
        "subscriptions": current_user.subscriptions or []
    }


@router.put("/preferences")
async def update_preferences(
    preferences_data: UserPreferences,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update user preferences and subscriptions"""
    current_user.preferences = preferences_data.preferences
    current_user.subscriptions = preferences_data.subscriptions
    db.commit()
    return {"message": "Preferences updated"}


@router.get("/history", response_model=List[HistoryResponse])
async def get_history(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user listening history"""
    history = db.query(UserHistory).filter(
        UserHistory.user_id == current_user.id
    ).order_by(UserHistory.updated_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for h in history:
        article_data = {
            "id": h.article.id,
            "title": h.article.title,
            "url": h.article.url,
            "topic": h.article.topic
        }
        result.append({
            "id": h.id,
            "article_id": h.article_id,
            "progress": h.progress,
            "liked": h.liked,
            "completed": h.completed,
            "article": article_data
        })
    return result


@router.post("/history/{article_id}/progress")
async def update_progress(
    article_id: int,
    progress: float,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update listening progress for an article"""
    history = db.query(UserHistory).filter(
        UserHistory.user_id == current_user.id,
        UserHistory.article_id == article_id
    ).first()
    
    if not history:
        history = UserHistory(
            user_id=current_user.id,
            article_id=article_id,
            progress=progress
        )
        db.add(history)
    else:
        history.progress = progress
        if progress >= 0.95:
            history.completed = True
    
    db.commit()
    return {"message": "Progress updated"}


@router.post("/history/{article_id}/like")
async def toggle_like(
    article_id: int,
    liked: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Like or unlike an article"""
    history = db.query(UserHistory).filter(
        UserHistory.user_id == current_user.id,
        UserHistory.article_id == article_id
    ).first()
    
    if not history:
        history = UserHistory(
            user_id=current_user.id,
            article_id=article_id,
            liked=liked
        )
        db.add(history)
    else:
        history.liked = liked
    
    db.commit()
    return {"message": "Like status updated", "liked": liked}

