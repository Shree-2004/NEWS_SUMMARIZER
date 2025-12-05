#!/bin/bash

echo "=========================================="
echo "News Bias Analyzer - Startup Script"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker and Docker Compose found"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠ .env file not found. Creating from template..."
    cp .env.example .env
    echo "✓ Created .env file. Please edit it with your configuration."
    echo ""
fi

# Start services
echo "Starting services..."
echo ""

docker-compose up -d

echo ""
echo "Waiting for services to be ready..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo ""
    echo "=========================================="
    echo "✓ Services started successfully!"
    echo "=========================================="
    echo ""
    echo "Access points:"
    echo "  - API:          http://localhost:8000"
    echo "  - API Docs:     http://localhost:8000/docs"
    echo "  - Database:     localhost:5432"
    echo ""
    echo "To run the processing pipeline:"
    echo "  docker-compose exec backend python backend/workflow.py"
    echo ""
    echo "To view logs:"
    echo "  docker-compose logs -f"
    echo ""
    echo "To stop services:"
    echo "  docker-compose down"
    echo ""
else
    echo "❌ Failed to start services. Check logs with:"
    echo "  docker-compose logs"
    exit 1
fi