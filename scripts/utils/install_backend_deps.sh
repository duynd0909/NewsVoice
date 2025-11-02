#!/bin/bash
# Install only backend dependencies

set -e

echo "📦 Installing Backend Dependencies..."

cd ../../backend

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip --quiet

# Install Python dependencies
echo "Installing Python packages..."
pip install -r requirements.txt

echo "✅ Backend dependencies installed!"

deactivate

