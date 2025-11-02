#!/bin/bash
# Install only frontend dependencies

set -e

echo "📦 Installing Frontend Dependencies..."

cd ../../frontend

# Check if Node.js is available
if ! command -v node &> /dev/null; then
    echo "❌ Error: Node.js not found. Please install Node.js 18+"
    exit 1
fi

# Install Node.js dependencies
echo "Installing Node.js packages..."
npm install

echo "✅ Frontend dependencies installed!"

