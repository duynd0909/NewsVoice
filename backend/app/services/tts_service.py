"""
Text-to-Speech service for converting articles to audio
"""
import os
from typing import Optional, Dict
from pathlib import Path
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class TTSService:
    """Service for converting text to speech"""
    
    def __init__(self):
        self.provider = settings.TTS_PROVIDER
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the TTS provider based on configuration"""
        if self.provider == "openai":
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        elif self.provider == "elevenlabs":
            try:
                from elevenlabs import generate, set_api_key
                if settings.ELEVENLABS_API_KEY:
                    set_api_key(settings.ELEVENLABS_API_KEY)
                    self.client = "elevenlabs"
                else:
                    self.client = None
            except ImportError:
                logger.warning("ElevenLabs library not installed")
                self.client = None
        elif self.provider == "aws_polly":
            import boto3
            if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
                self.client = boto3.client(
                    "polly",
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION
                )
            else:
                self.client = None
        else:
            self.client = None
    
    async def generate_audio(
        self,
        text: str,
        voice: str = "alloy",
        voice_gender: Optional[str] = "neutral",
        language: str = "en",
        output_path: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Generate audio from text
        
        Returns:
            Dictionary with 'file_path', 'duration', 'file_size' or None if failed
        """
        if not self.client:
            logger.error("TTS provider not initialized")
            return None
        
        try:
            # Ensure output directory exists
            if not output_path:
                storage_path = Path(settings.STORAGE_PATH) / "audio"
                storage_path.mkdir(parents=True, exist_ok=True)
                output_path = str(storage_path / f"audio_{hash(text) % 1000000}.mp3")
            
            if self.provider == "openai":
                return await self._generate_openai_tts(text, voice, output_path)
            elif self.provider == "elevenlabs":
                return await self._generate_elevenlabs_tts(text, voice, output_path)
            elif self.provider == "aws_polly":
                return await self._generate_polly_tts(text, voice, language, output_path)
        except Exception as e:
            logger.error(f"Error generating audio: {str(e)}")
            return None
    
    async def _generate_openai_tts(self, text: str, voice: str, output_path: str) -> Optional[Dict]:
        """Generate audio using OpenAI TTS"""
        try:
            response = self.client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text[:4000]  # Limit text length
            )
            
            # Save audio file
            with open(output_path, "wb") as f:
                f.write(response.content)
            
            # Get file size
            file_size = os.path.getsize(output_path)
            
            # Estimate duration (rough estimate: ~150 words per minute)
            word_count = len(text.split())
            duration = (word_count / 150) * 60  # seconds
            
            return {
                "file_path": output_path,
                "url": f"/storage/audio/{Path(output_path).name}",
                "duration": duration,
                "file_size": file_size
            }
        except Exception as e:
            logger.error(f"OpenAI TTS error: {str(e)}")
            return None
    
    async def _generate_elevenlabs_tts(self, text: str, voice: str, output_path: str) -> Optional[Dict]:
        """Generate audio using ElevenLabs TTS"""
        try:
            from elevenlabs import generate, save
            
            audio = generate(
                text=text[:5000],  # Limit text length
                voice=voice,
                model="eleven_monolingual_v1"
            )
            
            save(audio, output_path)
            
            file_size = os.path.getsize(output_path)
            word_count = len(text.split())
            duration = (word_count / 150) * 60
            
            return {
                "file_path": output_path,
                "url": f"/storage/audio/{Path(output_path).name}",
                "duration": duration,
                "file_size": file_size
            }
        except Exception as e:
            logger.error(f"ElevenLabs TTS error: {str(e)}")
            return None
    
    async def _generate_polly_tts(self, text: str, voice: str, language: str, output_path: str) -> Optional[Dict]:
        """Generate audio using AWS Polly"""
        try:
            response = self.client.synthesize_speech(
                Text=text[:3000],
                OutputFormat="mp3",
                VoiceId=voice,
                LanguageCode=language
            )
            
            # Save audio file
            with open(output_path, "wb") as f:
                f.write(response["AudioStream"].read())
            
            file_size = os.path.getsize(output_path)
            word_count = len(text.split())
            duration = (word_count / 150) * 60
            
            return {
                "file_path": output_path,
                "url": f"/storage/audio/{Path(output_path).name}",
                "duration": duration,
                "file_size": file_size
            }
        except Exception as e:
            logger.error(f"AWS Polly TTS error: {str(e)}")
            return None

