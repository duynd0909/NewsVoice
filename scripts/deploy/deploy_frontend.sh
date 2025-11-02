#!/bin/bash
# Deployment script for NewsVoice frontend

set -e

echo "🚀 Deploying NewsVoice Frontend..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env.local file exists
if [ ! -f "../frontend/.env.local" ]; then
    echo -e "${YELLOW}Warning: .env.local file not found${NC}"
    echo "Creating .env.local from template..."
    echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > ../frontend/.env.local
fi

# Navigate to frontend directory
cd ../frontend

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
npm install

# Check if running in production
if [ "$1" == "production" ]; then
    echo -e "${YELLOW}Building for production...${NC}"
    npm run build
    echo -e "${GREEN}Frontend built successfully!${NC}"
    echo "Run: npm start"
else
    echo -e "${GREEN}Frontend ready for development!${NC}"
    echo "Run: npm run dev"
fi

echo -e "${GREEN}✅ Frontend deployment complete!${NC}"

