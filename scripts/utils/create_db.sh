#!/bin/bash
# Create PostgreSQL database for NewsVoice

set -e

echo "🗄️  Creating NewsVoice database..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo -e "${RED}Error: PostgreSQL not found${NC}"
    echo "Please install PostgreSQL first"
    exit 1
fi

# Read database URL from .env or use defaults
DB_NAME="newsvoice"
DB_USER="newsvoice"
DB_PASSWORD="newsvoice"

if [ -f "../backend/.env" ]; then
    # Try to extract from .env file
    source ../backend/.env
    if [ -n "$DATABASE_URL" ]; then
        # Parse DATABASE_URL (postgresql://user:password@host/dbname)
        DB_NAME=$(echo $DATABASE_URL | sed -n 's/.*\/\([^?]*\).*/\1/p')
        DB_USER=$(echo $DATABASE_URL | sed -n 's/.*:\/\/\([^:]*\).*/\1/p')
        DB_PASSWORD=$(echo $DATABASE_URL | sed -n 's/.*:\/\/[^:]*:\([^@]*\).*/\1/p')
    fi
fi

echo -e "${YELLOW}Creating database: ${DB_NAME}${NC}"
echo -e "${YELLOW}User: ${DB_USER}${NC}"

# Create database (requires postgres user access)
sudo -u postgres psql <<EOF
CREATE DATABASE ${DB_NAME};
CREATE USER ${DB_USER} WITH PASSWORD '${DB_PASSWORD}';
ALTER ROLE ${DB_USER} SET client_encoding TO 'utf8';
ALTER ROLE ${DB_USER} SET default_transaction_isolation TO 'read committed';
ALTER ROLE ${DB_USER} SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE ${DB_NAME} TO ${DB_USER};
\q
EOF

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Database created successfully!${NC}"
    echo -e "${YELLOW}Next steps:${NC}"
    echo "1. Run: cd ../backend && python3 scripts/init_db.py"
    echo "2. Run: alembic upgrade head"
else
    echo -e "${RED}❌ Failed to create database${NC}"
    exit 1
fi

