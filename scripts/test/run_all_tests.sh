#!/bin/bash
# Run all tests

set -e

echo "🧪 Running all tests..."

# Backend tests
./run_backend_tests.sh

# Frontend tests
./run_frontend_tests.sh

echo "✅ All tests complete!"

