#!/bin/bash

# Multi-Agent Chat Platform Setup Script
echo "🚀 Multi-Agent Chat Platform Setup"
echo "=================================="

# Check if Docker is running
echo ""
echo "1. Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "Please start Docker Desktop and run this script again."
    exit 1
fi
echo "✅ Docker is running"

# Check if Ollama is installed
echo ""
echo "2. Checking Ollama..."
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama is not installed"
    echo "Installing Ollama..."
    brew install ollama
fi

# Start PostgreSQL
echo ""
echo "3. Starting PostgreSQL..."
docker-compose up -d
echo "Waiting for PostgreSQL to be ready..."
sleep 5

# Check if PostgreSQL is ready
until docker exec chatbot_postgres pg_isready -U admin -d chatbot > /dev/null 2>&1; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done
echo "✅ PostgreSQL is ready"

# Setup Backend
echo ""
echo "4. Setting up Backend..."
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env 2>/dev/null || cat > .env << EOF
DATABASE_URL=postgresql://admin:password@localhost:5432/chatbot
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=ollama/llama2
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
HOST=0.0.0.0
PORT=8000
DEBUG=True
LOG_LEVEL=INFO
EOF
fi

cd ..
echo "✅ Backend setup complete"

# Setup Frontend
echo ""
echo "5. Setting up Frontend..."
cd frontend

# Install dependencies
echo "Installing Node dependencies..."
npm install --silent

cd ..
echo "✅ Frontend setup complete"

# Check Ollama and models
echo ""
echo "6. Checking Ollama models..."
python3 scripts/check_ollama.py

# Seed database
echo ""
echo "7. Seeding database..."
cd backend
source venv/bin/activate
python ../scripts/seed_data.py
cd ..

echo ""
echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "To start the application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python -m uvicorn app.main:app --reload"
echo ""
echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "Then open: http://localhost:5173"
echo ""



