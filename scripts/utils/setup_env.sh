#!/bin/bash
# Setup environment files from examples

set -e

echo "🔧 Setting up environment files..."

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Backend .env
if [ ! -f "../backend/.env" ]; then
    echo -e "${YELLOW}Creating backend/.env from template...${NC}"
    cp ../backend/.env.example ../backend/.env
    echo -e "${GREEN}✓ Backend .env created${NC}"
    echo -e "${YELLOW}⚠️  Please edit backend/.env with your configuration${NC}"
else
    echo "Backend .env already exists"
fi

# Frontend .env.local
if [ ! -f "../frontend/.env.local" ]; then
    echo -e "${YELLOW}Creating frontend/.env.local...${NC}"
    echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > ../frontend/.env.local
    echo -e "${GREEN}✓ Frontend .env.local created${NC}"
else
    echo "Frontend .env.local already exists"
fi

# Mobile .env
if [ ! -f "../mobile/.env" ]; then
    echo -e "${YELLOW}Creating mobile/.env...${NC}"
    echo "EXPO_PUBLIC_API_URL=http://localhost:8000" > ../mobile/.env
    echo -e "${GREEN}✓ Mobile .env created${NC}"
else
    echo "Mobile .env already exists"
fi

echo -e "${GREEN}✅ Environment setup complete!${NC}"

