#!/bin/bash
# Run frontend tests

set -e

echo "🧪 Running frontend tests..."

cd ../frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    npm install
fi

# Run tests (if configured)
if [ -f "package.json" ] && grep -q "\"test\"" package.json; then
    npm test
else
    echo "No test script configured in package.json"
    echo "Consider adding Jest or React Testing Library"
fi

echo "✅ Tests complete!"

