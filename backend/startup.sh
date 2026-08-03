#!/bin/bash
# Azure App Service Linux Startup Script for FastAPI
set -e

echo "Starting Azure App Service initialization..."

# Run database migrations
echo "Running Alembic database migrations..."
python -m alembic upgrade head

# Ensure persistent storage directories exist
mkdir -p /var/data/chroma /var/data/uploads/raw /var/data/uploads/processed /var/data/uploads/cache

# Start Uvicorn production server
echo "Starting Uvicorn application server..."
exec uvicorn src.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --workers 2
