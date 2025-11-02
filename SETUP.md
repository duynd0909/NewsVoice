# NewsVoice Setup Guide

This guide will help you set up and run the NewsVoice application.

## Quick Start

### 1. Prerequisites

Ensure you have the following installed:
- Python 3.10+
- Node.js 18+
- PostgreSQL 12+
- Redis (optional, for caching)

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your settings (especially DATABASE_URL and OPENAI_API_KEY)

# Initialize database
python3 scripts/init_db.py

# Run database migrations (if using Alembic)
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

The backend API will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

### 4. Running Background Tasks

To scrape articles from news sources, run:

```bash
cd backend
source venv/bin/activate
python3 scripts/scrape_articles.py
```

Set up a cron job to run this periodically:

```bash
# Run every hour
0 * * * * cd /path/to/NewsVoice/backend && source venv/bin/activate && python3 scripts/scrape_articles.py
```

## Docker Setup

To run everything with Docker:

```bash
cd docker
docker-compose up -d
```

This will start:
- PostgreSQL on port 5432
- Redis on port 6379
- Backend API on port 8000
- Frontend on port 3000

## Configuration

### Required Environment Variables

**Backend (.env):**
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - Secret key for JWT tokens
- `OPENAI_API_KEY` - OpenAI API key (for NLP and TTS)

**Frontend (.env.local):**
- `NEXT_PUBLIC_API_URL` - Backend API URL

### Optional Configuration

- `TTS_PROVIDER` - Choose TTS provider (openai, elevenlabs, aws_polly)
- `REDIS_URL` - Redis connection string (for caching)
- `STORAGE_PATH` - Path for storing audio files

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env file
- Verify database exists: `createdb newsvoice`

### API Key Issues
- Ensure OPENAI_API_KEY is set correctly
- Check API quota/billing on OpenAI dashboard

### Frontend Can't Connect to Backend
- Check NEXT_PUBLIC_API_URL matches backend URL
- Ensure backend is running
- Check CORS settings in backend config

## Next Steps

1. Add your OpenAI API key to `.env`
2. Initialize the database with default sources
3. Run the scraper to collect articles
4. Register a user account
5. Start listening to your personalized news feed!

## Support

For issues or questions, please check the README.md or create an issue on GitHub.

