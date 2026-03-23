#!/bin/bash

# ioc-enrichment-bot deployment script
set -e

echo "🚀 Starting in-house deployment of ioc-enrichment-bot..."

# 1. Initialize data directory
mkdir -p data

# 2. Check for .env
if [ ! -f .env ]; then
    echo "⚠️ .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env. Please edit it to disable MOCK_MODE if desired."
fi

# 3. Initialize DB and Pull latest intelligence
if [ -d "venv" ]; then
    echo "📦 Initializing database and updating threat feeds..."
    PYTHONPATH=src ./venv/bin/python -m app.cli config-init
    PYTHONPATH=src ./venv/bin/python -m app.cli update-feeds
else
    echo "⏭️ Skipping initialization (venv not found). Will run inside container."
fi

# 4. Build and Start via Docker
echo "🏗️ Building and starting Docker container..."
docker compose up -d --build

echo "✅ Deployment complete!"
echo "📍 REST API: http://localhost:8000"
echo "📍 Swagger UI: http://localhost:8000/docs"
echo "📍 Health Check: http://localhost:8000/health"
