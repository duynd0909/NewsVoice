#!/bin/bash
# Check if all required dependencies are installed

echo "🔍 Checking dependencies..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

missing=0

# Check Python
if command -v python3 &> /dev/null; then
    python_version=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    echo -e "${GREEN}✓ Python ${python_version} installed${NC}"
else
    echo -e "${RED}✗ Python 3 not found${NC}"
    missing=$((missing + 1))
fi

# Check Node.js
if command -v node &> /dev/null; then
    node_version=$(node --version)
    echo -e "${GREEN}✓ Node.js ${node_version} installed${NC}"
else
    echo -e "${RED}✗ Node.js not found${NC}"
    missing=$((missing + 1))
fi

# Check npm
if command -v npm &> /dev/null; then
    npm_version=$(npm --version)
    echo -e "${GREEN}✓ npm ${npm_version} installed${NC}"
else
    echo -e "${RED}✗ npm not found${NC}"
    missing=$((missing + 1))
fi

# Check PostgreSQL
if command -v psql &> /dev/null; then
    psql_version=$(psql --version | cut -d' ' -f3)
    echo -e "${GREEN}✓ PostgreSQL ${psql_version} installed${NC}"
else
    echo -e "${YELLOW}⚠ PostgreSQL not found (optional but recommended)${NC}"
fi

# Check Docker
if command -v docker &> /dev/null; then
    docker_version=$(docker --version | cut -d' ' -f3 | cut -d',' -f1)
    echo -e "${GREEN}✓ Docker ${docker_version} installed${NC}"
else
    echo -e "${YELLOW}⚠ Docker not found (optional)${NC}"
fi

# Check Redis
if command -v redis-cli &> /dev/null; then
    echo -e "${GREEN}✓ Redis installed${NC}"
else
    echo -e "${YELLOW}⚠ Redis not found (optional)${NC}"
fi

if [ $missing -eq 0 ]; then
    echo -e "\n${GREEN}✅ All required dependencies are installed!${NC}"
    exit 0
else
    echo -e "\n${RED}❌ Missing ${missing} required dependency(ies)${NC}"
    exit 1
fi

