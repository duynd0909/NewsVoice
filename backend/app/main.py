"""
NewsVoice Backend - FastAPI Main Application
"""
import logging
import sys
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import auth, sources, articles, audio, user

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Set log level for uvicorn access logs
logging.getLogger("uvicorn.access").setLevel(logging.INFO)

app = FastAPI(
    title="NewsVoice API",
    description="AI-powered News & Magazine Audio Reader API",
    version="1.0.0"
)

logger.info("🚀 Starting NewsVoice API...")
logger.info(f"API Version: {app.version}")

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    start_time = time.time()
    
    # Log request with auth header info (masked)
    auth_header = request.headers.get("Authorization", "None")
    auth_info = "Bearer ***" if auth_header.startswith("Bearer ") else "None"
    logger.info(f"➡️  {request.method} {request.url.path} - Client: {request.client.host if request.client else 'unknown'} - Auth: {auth_info}")
    
    # Process request
    response = await call_next(request)
    
    # Log response
    process_time = time.time() - start_time
    logger.info(f"⬅️  {request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.3f}s")
    
    return response

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(sources.router, prefix="/api/v1/sources", tags=["Sources"])
app.include_router(articles.router, prefix="/api/v1/articles", tags=["Articles"])
app.include_router(audio.router, prefix="/api/v1/audio", tags=["Audio"])
app.include_router(user.router, prefix="/api/v1/user", tags=["User"])


@app.on_event("startup")
async def startup_event():
    """Log startup information"""
    logger.info("✅ NewsVoice API is ready!")
    logger.info(f"📡 CORS origins: {settings.CORS_ORIGINS}")
    logger.info(f"🗄️  Database: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'configured'}")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "NewsVoice API is running", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {"status": "healthy", "service": "NewsVoice API"}

