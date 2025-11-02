#!/bin/bash
# Deployment script for NewsVoice backend

set -e

echo "🚀 Deploying NewsVoice Backend..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f "../backend/.env" ]; then
    echo -e "${RED}Error: .env file not found in backend directory${NC}"
    echo "Please create .env file from .env.example"
    exit 1
fi

# Navigate to backend directory
cd ../backend

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo -e "${YELLOW}Activating virtual environment...${NC}"
    source venv/bin/activate
fi

# Install/update dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -r requirements.txt

# Run database migrations
echo -e "${YELLOW}Running database migrations...${NC}"
alembic upgrade head

# Initialize database if needed
echo -e "${YELLOW}Initializing database...${NC}"
python3 scripts/init_db.py

# Check if running in production
if [ "$1" == "production" ]; then
    echo -e "${YELLOW}Starting production server...${NC}"
    # Use gunicorn for production
    gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
else
    echo -e "${GREEN}Backend ready for development!${NC}"
    echo "Run: uvicorn app.main:app --reload"
fi

echo -e "${GREEN}✅ Backend deployment complete!${NC}"

