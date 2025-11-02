#!/bin/bash
# Run backend tests

set -e

echo "🧪 Running backend tests..."

cd ../backend

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Install test dependencies if needed
pip install -q pytest pytest-asyncio pytest-cov

# Run tests
pytest tests/ -v --cov=app --cov-report=term-missing

echo "✅ Tests complete!"

