"""
Article model
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Article(Base):
    __tablename__ = "articles"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    url = Column(String, unique=True, nullable=False, index=True)
    summary = Column(Text, nullable=True)
    full_text = Column(Text, nullable=True)
    topic = Column(String, nullable=True, index=True)  # politics, tech, health, etc.
    published_at = Column(DateTime(timezone=True), nullable=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    
    # Metadata
    keywords = Column(JSON, default=[])
    categories = Column(JSON, default=[])
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    source = relationship("Source", back_populates="articles")
    audio_files = relationship("AudioFile", back_populates="article")
    user_history = relationship("UserHistory", back_populates="article")

