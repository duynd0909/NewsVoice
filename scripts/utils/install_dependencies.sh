#!/bin/bash
# Install all dependencies for NewsVoice project (backend, frontend, mobile)

set -e

echo "📦 Installing NewsVoice dependencies..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Track if any step fails
FAILED=0

# Function to print section header
print_section() {
    echo ""
    echo -e "${BLUE}════════════════════════════════════════${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}════════════════════════════════════════${NC}"
}

# Function to handle errors
handle_error() {
    echo -e "${RED}✗ Error: $1${NC}"
    FAILED=1
}

# Backend dependencies
print_section "Installing Backend Dependencies"
cd ../backend

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    handle_error "Python 3 not found. Please install Python 3.10+"
    cd ../scripts/utils
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip --quiet

# Install Python dependencies
echo -e "${YELLOW}Installing Python packages...${NC}"
PIP_OUTPUT=$(pip install -r requirements.txt 2>&1)
PIP_STATUS=$?

if [ $PIP_STATUS -eq 0 ]; then
    echo -e "${GREEN}✓ Backend dependencies installed${NC}"
else
    # Check for SQLAlchemy Python 3.13 compatibility error
    if echo "$PIP_OUTPUT" | grep -q "SQLCoreOperations.*TypingOnly"; then
        echo ""
        echo -e "${YELLOW}⚠️  SQLAlchemy Python 3.13 compatibility issue detected${NC}"
        echo -e "${YELLOW}Upgrading SQLAlchemy to compatible version...${NC}"
        pip install --upgrade "sqlalchemy>=2.0.25"
        echo -e "${GREEN}✓ SQLAlchemy upgraded${NC}"
        # Continue with installation
        pip install -r requirements.txt
        exit 0
    fi
    
    # Check for FastAPI/Pydantic Python 3.13 compatibility error
    if echo "$PIP_OUTPUT" | grep -q "AttributeError.*FieldInfo.*has no attribute 'in_'"; then
        echo ""
        echo -e "${YELLOW}⚠️  FastAPI/Pydantic Python 3.13 compatibility issue detected${NC}"
        echo -e "${YELLOW}Upgrading FastAPI and Pydantic to compatible versions...${NC}"
        pip install --upgrade \
            "fastapi>=0.109.0" \
            "pydantic>=2.6.0" \
            "pydantic-settings>=2.2.0" \
            "uvicorn[standard]>=0.27.0"
        echo -e "${GREEN}✓ FastAPI/Pydantic upgraded${NC}"
        # Continue with installation
        pip install -r requirements.txt
        exit 0
    fi
    
    # Check for psycopg2-specific error
    if echo "$PIP_OUTPUT" | grep -q "pg_config executable not found"; then
        echo ""
        echo -e "${YELLOW}⚠️  psycopg2-binary installation issue detected${NC}"
        echo -e "${YELLOW}Trying alternative installation method...${NC}"
        
        # Try upgrading pip, setuptools, wheel first
        pip install --upgrade pip setuptools wheel --quiet
        
        # Try installing psycopg2-binary separately with no cache
        if pip install psycopg2-binary --no-cache-dir --upgrade 2>&1 | grep -q "error"; then
            echo ""
            echo -e "${RED}Failed to install psycopg2-binary${NC}"
            echo -e "${YELLOW}Options to fix this:${NC}"
            echo ""
            echo "1. Run the fix script:"
            echo "   ./scripts/utils/fix_psycopg2.sh"
            echo ""
            echo "2. Or manually install PostgreSQL (macOS):"
            echo "   brew install postgresql"
            echo "   Then run: ./scripts/utils/fix_psycopg2.sh"
            echo ""
            echo "3. Or use Python 3.11 or 3.12 (better psycopg2-binary support)"
            echo ""
            FAILED=1
        else
            # Install remaining requirements (skip psycopg2-binary since it's already installed)
            echo -e "${YELLOW}Continuing with remaining packages...${NC}"
            # Create temp requirements without psycopg2-binary
            grep -v "^psycopg2-binary" requirements.txt > /tmp/requirements_no_psycopg2.txt
            pip install -r /tmp/requirements_no_psycopg2.txt
            rm /tmp/requirements_no_psycopg2.txt
            echo -e "${GREEN}✓ Backend dependencies installed${NC}"
        fi
    else
        echo "$PIP_OUTPUT"
        handle_error "Failed to install backend dependencies"
    fi
fi

deactivate
cd ../scripts/utils

# Frontend dependencies
print_section "Installing Frontend Dependencies"
cd ../../frontend

# Check if Node.js is available
if ! command -v node &> /dev/null; then
    handle_error "Node.js not found. Please install Node.js 18+"
    cd ../scripts/utils
    exit 1
fi

# Check if npm is available
if ! command -v npm &> /dev/null; then
    handle_error "npm not found. Please install npm"
    cd ../scripts/utils
    exit 1
fi

echo -e "${YELLOW}Node version: $(node --version)${NC}"
echo -e "${YELLOW}npm version: $(npm --version)${NC}"

# Install Node.js dependencies
echo -e "${YELLOW}Installing Node.js packages...${NC}"
if npm install; then
    echo -e "${GREEN}✓ Frontend dependencies installed${NC}"
else
    handle_error "Failed to install frontend dependencies"
fi

cd ../scripts/utils

# Mobile dependencies
print_section "Installing Mobile Dependencies"
cd ../../mobile

# Check if Expo CLI is recommended (but not required for npm install)
echo -e "${YELLOW}Installing Node.js packages for mobile...${NC}"
if npm install; then
    echo -e "${GREEN}✓ Mobile dependencies installed${NC}"
    echo -e "${YELLOW}Note: Install Expo CLI globally for easier development:${NC}"
    echo -e "${YELLOW}  npm install -g expo-cli${NC}"
else
    handle_error "Failed to install mobile dependencies"
fi

cd ../scripts/utils

# Summary
echo ""
print_section "Installation Summary"

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All dependencies installed successfully!${NC}"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo -e "1. Setup environment files: ./scripts/utils/setup_env.sh"
    echo -e "2. Configure .env files with your API keys"
    echo -e "3. Initialize database: ./scripts/utils/create_db.sh"
    echo -e "4. Start development: ./scripts/start_dev.sh"
    echo ""
    exit 0
else
    echo -e "${RED}❌ Some dependencies failed to install${NC}"
    echo -e "${YELLOW}Please check the errors above and try again${NC}"
    echo ""
    exit 1
fi

