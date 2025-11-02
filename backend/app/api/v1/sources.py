"""
News sources endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.source import Source
from app.api.v1.auth import get_current_user
from app.models.user import User
from pydantic import BaseModel

router = APIRouter()


class SourceCreate(BaseModel):
    name: str
    url: str
    rss_link: str = None
    language: str = "en"


class SourceResponse(BaseModel):
    id: int
    name: str
    url: str
    rss_link: str = None
    language: str
    is_active: bool
    is_default: bool
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[SourceResponse])
async def get_sources(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all available news sources"""
    sources = db.query(Source).filter(Source.is_active == True).all()
    return sources


@router.post("/", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_source(
    source_data: SourceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a custom news source"""
    source = Source(
        name=source_data.name,
        url=source_data.url,
        rss_link=source_data.rss_link,
        language=source_data.language,
        is_default=False
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


@router.get("/default", response_model=List[SourceResponse])
async def get_default_sources(
    db: Session = Depends(get_db)
):
    """Get default news sources (public endpoint)"""
    sources = db.query(Source).filter(
        Source.is_default == True,
        Source.is_active == True
    ).all()
    return sources


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a custom source (non-default only)"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    if source.is_default:
        raise HTTPException(status_code=403, detail="Cannot delete default source")
    db.delete(source)
    db.commit()
    return None

