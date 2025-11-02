#!/bin/bash
# Deploy both backend and frontend

set -e

echo "🚀 Deploying NewsVoice Full Stack..."

# Run backend deployment
./deploy_backend.sh $1

# Run frontend deployment
./deploy_frontend.sh $1

echo "✅ Full stack deployment complete!"

