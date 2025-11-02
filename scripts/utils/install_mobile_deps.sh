#!/bin/bash
# Install only mobile dependencies

set -e

echo "📦 Installing Mobile Dependencies..."

cd ../../mobile

# Check if Node.js is available
if ! command -v node &> /dev/null; then
    echo "❌ Error: Node.js not found. Please install Node.js 18+"
    exit 1
fi

# Install Node.js dependencies
echo "Installing Node.js packages..."
npm install

echo "✅ Mobile dependencies installed!"
echo ""
echo "💡 Tip: Install Expo CLI globally for easier development:"
echo "   npm install -g expo-cli"

