"""
Audio endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.models.article import Article
from app.models.audio_file import AudioFile
from app.api.v1.auth import get_current_user
from app.models.user import User
from app.services.tts_service import TTSService
from app.services.nlp_service import NLPService
from pydantic import BaseModel

router = APIRouter()
tts_service = TTSService()
nlp_service = NLPService()


class AudioResponse(BaseModel):
    id: int
    article_id: int
    tts_url: str
    voice: str
    voice_gender: Optional[str]
    language: str
    duration: Optional[float]
    file_size: Optional[int]
    
    class Config:
        from_attributes = True


class AudioGenerateRequest(BaseModel):
    article_id: int
    voice: str = "alloy"
    voice_gender: Optional[str] = "neutral"
    summarize: bool = True


async def generate_audio_background(article_id: int, voice: str, voice_gender: Optional[str], summarize: bool, db: Session):
    """Background task to generate audio for an article"""
    try:
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            return
        
        # Get text to convert
        text = article.full_text or article.summary or article.title
        
        # Summarize if requested and text is too long
        if summarize and len(text) > 1000:
            text = await nlp_service.summarize_article(text, max_length=500)
        
        # Generate audio
        audio_result = await tts_service.generate_audio(
            text=text,
            voice=voice,
            voice_gender=voice_gender,
            language=article.source.language if article.source else "en"
        )
        
        if audio_result:
            # Save audio file record
            audio_file = AudioFile(
                article_id=article_id,
                tts_url=audio_result["url"],
                voice=voice,
                voice_gender=voice_gender,
                language=article.source.language if article.source else "en",
                duration=audio_result.get("duration"),
                file_size=audio_result.get("file_size")
            )
            db.add(audio_file)
            db.commit()
    except Exception as e:
        print(f"Error generating audio in background: {str(e)}")


@router.get("/article/{article_id}", response_model=Optional[AudioResponse])
async def get_article_audio(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get audio file for an article"""
    audio_file = db.query(AudioFile).filter(AudioFile.article_id == article_id).first()
    return audio_file


@router.post("/generate", response_model=AudioResponse, status_code=202)
async def generate_audio(
    request: AudioGenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate audio for an article (async)"""
    article = db.query(Article).filter(Article.id == request.article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Check if audio already exists
    existing_audio = db.query(AudioFile).filter(AudioFile.article_id == request.article_id).first()
    if existing_audio:
        return existing_audio
    
    # Add background task to generate audio
    background_tasks.add_task(
        generate_audio_background,
        request.article_id,
        request.voice,
        request.voice_gender,
        request.summarize,
        db
    )
    
    # Return a placeholder response
    # In production, you'd want to track job status
    raise HTTPException(
        status_code=202,
        detail="Audio generation started. Check status later.",
        headers={"Location": f"/api/v1/audio/article/{request.article_id}"}
    )

