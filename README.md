# NewsVoice - AI-Powered News & Magazine Audio Reader

An AI-driven application that collects articles from newspapers and magazines, summarizes or transcribes them, and converts them into audio for users to listen to across platforms.

## Features

- 📰 **Content Gathering**: Automatic collection from default and custom news sources
- 🧩 **AI Processing**: NLP-based summarization and topic extraction
- 🔊 **Text-to-Speech**: High-quality audio conversion
- 🎧 **Audio Player**: Play, pause, skip, and manage your personalized audio news feed
- 🌍 **Multi-Platform**: Web app (React/Next.js), with mobile support planned
- 👤 **User Accounts**: Personalized feeds and listening history

## Tech Stack

### Backend

- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL
- **AI/NLP**: OpenAI GPT API
- **TTS**: OpenAI TTS / ElevenLabs / AWS Polly
- **Web Scraping**: Newspaper3k, BeautifulSoup, RSS feeds

### Frontend

- **Framework**: Next.js 14 (React)
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **API Client**: Axios

## Project Structure

```
NewsVoice/
├── backend/
│   ├── app/
│   │   ├── api/v1/        # API endpoints
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   └── core/           # Configuration
│   └── scripts/            # Utility scripts
├── frontend/
│   └── src/
│       ├── pages/          # Next.js pages
│       ├── components/     # React components
│       └── lib/            # Utilities and API client
└── docker/                 # Docker configurations
```

## Quick Start

### Install All Dependencies

The easiest way to get started is to use the installation script:

```bash
./scripts/install.sh
```

This will automatically:

- Set up Python virtual environment
- Install all backend dependencies
- Install all frontend dependencies
- Install all mobile dependencies

Then continue with the setup steps below.

## Setup Instructions

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL
- OpenAI API key (or other TTS provider)

### Backend Setup

1. Navigate to backend directory:

```bash
cd backend
```

2. Create virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create `.env` file:

```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Initialize database:

You can initialize the database in two ways:

**Option A: Using the helper script (recommended):**

```bash
cd backend
./scripts/init_db.sh
```

**Option B: Running the Python script directly:**

```bash
cd backend
source venv/bin/activate  # If using virtual environment
python3 scripts/init_db.py
```

**Option C: Using Alembic migrations:**

```bash
cd backend
source venv/bin/activate
alembic upgrade head
```

The `init_db.py` script will:

- Create all database tables
- Add default news sources (Reuters, BBC News, The Guardian)

6. Run the server:

```bash
uvicorn app.main:app --reload
```

### Frontend Setup

1. Navigate to frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Create `.env.local` file:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Run development server:

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Environment Variables

### Backend (.env)

```
DATABASE_URL=postgresql://user:password@localhost/newsvoice
SECRET_KEY=your-secret-key-here
OPENAI_API_KEY=your-openai-api-key
TTS_PROVIDER=openai  # openai, elevenlabs, aws_polly
STORAGE_PATH=./storage
```

### Frontend (.env.local)

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Usage

1. **Register/Login**: Create an account or login
2. **Add Sources**: Configure your news sources
3. **Browse Feed**: View personalized news feed
4. **Listen**: Click on articles to generate and play audio
5. **Manage**: View history and preferences

## Running Background Tasks

To scrape articles periodically, run:

```bash
cd backend
source venv/bin/activate
python3 scripts/scrape_articles.py
```

Or set up a cron job:

```bash
0 * * * * cd /path/to/NewsVoice/backend && source venv/bin/activate && python3 scripts/scrape_articles.py
```

## Docker Setup (Coming Soon)

Docker configurations will be available for easy deployment.

## API Endpoints

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/token` - Login
- `GET /api/v1/auth/me` - Get current user
- `GET /api/v1/sources/` - Get all sources
- `POST /api/v1/sources/` - Add custom source
- `GET /api/v1/articles/feed` - Get personalized feed
- `GET /api/v1/articles/{id}` - Get article details
- `POST /api/v1/audio/generate` - Generate audio for article
- `GET /api/v1/user/history` - Get listening history

## Troubleshooting

If you encounter issues during setup, check the [TROUBLESHOOTING.md](TROUBLESHOOTING.md) guide for common issues and solutions.

Common issues:

- **psycopg2-binary installation fails**: Run `./scripts/utils/fix_psycopg2.sh` or see troubleshooting guide
- **Database connection errors**: Ensure PostgreSQL is running
- **Frontend can't connect**: Check API URL in `.env.local`

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
