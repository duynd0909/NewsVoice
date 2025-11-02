#!/bin/bash
# Fix Python 3.13 compatibility issues (SQLAlchemy, FastAPI, Pydantic)

set -e

echo "🔧 Fixing Python 3.13 compatibility issues..."

cd ../../backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run install script first."
    exit 1
fi

source venv/bin/activate

echo "Upgrading packages to Python 3.13 compatible versions..."
pip install --upgrade \
    "sqlalchemy>=2.0.25" \
    "fastapi>=0.109.0" \
    "pydantic>=2.6.0" \
    "pydantic-settings>=2.2.0" \
    "uvicorn[standard]>=0.27.0"

echo "✅ Packages updated for Python 3.13 compatibility!"
echo ""
echo "Try starting the server again:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  uvicorn app.main:app --reload"

deactivate

