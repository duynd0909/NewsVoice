#!/bin/bash
# Initialize database with tables and default sources

set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
# Get the backend directory (parent of scripts directory)
BACKEND_DIR="$( cd "$SCRIPT_DIR/.." && pwd )"

echo "🗄️  Initializing NewsVoice database..."

# Change to backend directory
cd "$BACKEND_DIR"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
fi

# Run the initialization script
echo "Running database initialization..."
python3 scripts/init_db.py

echo "✅ Database initialization complete!"

