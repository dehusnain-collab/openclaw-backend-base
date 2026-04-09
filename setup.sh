#!/bin/bash

# OpenClaw Backend Base - Setup Script

set -e

echo "🚀 Setting up OpenClaw Backend Base..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✅ Python $PYTHON_VERSION detected"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Install additional packages for testing
echo "🧪 Installing test dependencies..."
pip install pyyaml

# Copy environment file
if [ ! -f ".env" ]; then
    echo "📄 Copying environment file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p logs
mkdir -p data/redis
mkdir -p data/postgres

# Test imports
echo "🔍 Testing Python imports..."
python3 -c "
try:
    import pydantic_settings
    import sqlalchemy
    from jose import jwt
    import redis
    import celery
    print('✅ All core imports successful')
except ImportError as e:
    print(f'❌ Import error: {e}')
    exit(1)
"

# Test Docker Compose
echo "🐳 Testing Docker Compose configuration..."
if command -v docker-compose &> /dev/null || command -v docker compose &> /dev/null; then
    echo "✅ Docker Compose is available"
else
    echo "⚠️  Docker Compose not found. Please install Docker and Docker Compose."
fi

echo ""
echo "=========================================="
echo "🎉 Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Start services: docker-compose up -d"
echo "3. Run the application: uvicorn app.main:app --reload"
echo "4. Access API docs: http://localhost:8000/docs"
echo ""
echo "For development:"
echo "- Start Celery worker: celery -A app.core.celery_app.celery_app worker --loglevel=info"
echo "- Start Celery beat: celery -A app.core.celery_app.celery_app beat --loglevel=info"
echo "=========================================="