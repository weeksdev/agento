#!/bin/bash

# Multi-Agent Chat Platform - Start Script
# This script starts all services and opens the browser

set -e

echo "🚀 Multi-Agent Chat Platform - Startup"
echo "======================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PROJECT_DIR="/Users/andrewweeks/repos/builder_agent"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

# Function to check if a process is running on a port
check_port() {
    lsof -i :$1 > /dev/null 2>&1
}

# Function to kill process on a port
kill_port() {
    local port=$1
    local name=$2
    
    if check_port $port; then
        echo -e "${YELLOW}⚠️  Port $port is in use. Killing existing process...${NC}"
        lsof -ti :$port | xargs kill -9 2>/dev/null
        sleep 1
        
        if check_port $port; then
            echo -e "${RED}❌ Failed to free port $port${NC}"
            echo "Please manually kill the process:"
            lsof -i :$port
            return 1
        else
            echo -e "${GREEN}✅ Port $port is now free${NC}"
        fi
    fi
    return 0
}

# Function to wait for a service to be ready
wait_for_service() {
    local url=$1
    local name=$2
    local max_attempts=30
    local attempt=0
    
    echo -e "${BLUE}⏳ Waiting for $name to be ready...${NC}"
    while [ $attempt -lt $max_attempts ]; do
        if curl -s "$url" > /dev/null 2>&1; then
            echo -e "${GREEN}✅ $name is ready!${NC}"
            return 0
        fi
        attempt=$((attempt + 1))
        sleep 1
        echo -n "."
    done
    echo ""
    echo -e "${RED}❌ $name failed to start${NC}"
    return 1
}

# Check prerequisites
echo ""
echo -e "${BLUE}1. Checking prerequisites...${NC}"

# Check Docker
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running!${NC}"
    echo "Please start Docker Desktop and run this script again."
    exit 1
fi
echo -e "${GREEN}✅ Docker is running${NC}"

# Check if PostgreSQL container exists
if ! docker ps | grep chatbot_postgres > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  PostgreSQL container not running. Starting it...${NC}"
    cd "$PROJECT_DIR"
    docker-compose up -d
    echo -e "${GREEN}✅ PostgreSQL started${NC}"
else
    echo -e "${GREEN}✅ PostgreSQL is already running${NC}"
fi

# Check Ollama
if ! pgrep -f "ollama serve" > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Ollama not running. Starting it...${NC}"
    nohup ollama serve > /tmp/ollama.log 2>&1 &
    sleep 3
    echo -e "${GREEN}✅ Ollama started${NC}"
else
    echo -e "${GREEN}✅ Ollama is already running${NC}"
fi

# Check for backend port and kill if occupied
echo ""
echo -e "${BLUE}2. Starting Backend...${NC}"

# Kill any process on port 8000
kill_port 8000 "Backend" || exit 1

cd "$BACKEND_DIR"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ Virtual environment not found!${NC}"
    echo "Please run: cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Start backend
echo -e "${BLUE}   Starting backend server...${NC}"
source venv/bin/activate
nohup python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > /tmp/backend.pid

# Wait for backend to be ready
wait_for_service "http://localhost:8000/" "Backend"

# Check for frontend port and kill if occupied
echo ""
echo -e "${BLUE}3. Starting Frontend...${NC}"

# Kill any process on port 5173
kill_port 5173 "Frontend" || exit 1

cd "$FRONTEND_DIR"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}⚠️  Node modules not found. Installing...${NC}"
    npm install
fi

# Start frontend
echo -e "${BLUE}   Starting frontend server...${NC}"
nohup npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID > /tmp/frontend.pid

# Wait for frontend to be ready
sleep 3
wait_for_service "http://localhost:5173/" "Frontend"

# All services started
echo ""
echo -e "${GREEN}=======================================${NC}"
echo -e "${GREEN}✅ All services are running!${NC}"
echo -e "${GREEN}=======================================${NC}"
echo ""
echo -e "${BLUE}📊 Service Status:${NC}"
echo -e "  🗄️  PostgreSQL: http://localhost:5432"
echo -e "  🤖 Ollama:      http://localhost:11434"
echo -e "  🔧 Backend API: http://localhost:8000"
echo -e "  📚 API Docs:    http://localhost:8000/docs"
echo -e "  🎨 Frontend:    http://localhost:5173"
echo ""
echo -e "${BLUE}📝 Logs:${NC}"
echo -e "  Backend:  tail -f /tmp/backend.log"
echo -e "  Frontend: tail -f /tmp/frontend.log"
echo -e "  Ollama:   tail -f /tmp/ollama.log"
echo ""
echo -e "${BLUE}🛑 To stop all services, run:${NC}"
echo -e "  ./stop.sh"
echo ""

# Open browser
echo -e "${BLUE}🌐 Opening browser...${NC}"
sleep 2

# Detect OS and open browser accordingly
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open http://localhost:5173
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    if command -v xdg-open > /dev/null; then
        xdg-open http://localhost:5173
    elif command -v gnome-open > /dev/null; then
        gnome-open http://localhost:5173
    fi
else
    echo -e "${YELLOW}⚠️  Could not detect OS. Please open http://localhost:5173 manually.${NC}"
fi

echo ""
echo -e "${GREEN}✨ Ready to chat! Have fun! ✨${NC}"
echo ""
echo -e "${YELLOW}Press Ctrl+C to see running processes (services will keep running in background)${NC}"
echo -e "${YELLOW}Run './stop.sh' to stop all services${NC}"
echo ""

# Keep script running to show any immediate errors
sleep 3

# Show recent logs
echo -e "${BLUE}Recent backend logs:${NC}"
tail -20 /tmp/backend.log | grep -v "sqlalchemy.engine.Engine" || true
echo ""

# Check health
echo -e "${BLUE}Health check:${NC}"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend is healthy${NC}"
else
    echo -e "${YELLOW}⚠️  Backend health check pending...${NC}"
fi

if curl -s http://localhost:5173/ > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is healthy${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend health check pending...${NC}"
fi

echo ""
echo -e "${GREEN}🎉 Startup complete! Check your browser.${NC}"

