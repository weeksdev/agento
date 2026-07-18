#!/bin/bash

# Multi-Agent Chat Platform - Stop Script
# This script stops all running services

echo "🛑 Stopping Multi-Agent Chat Platform"
echo "======================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Stop backend
echo -e "${BLUE}Stopping backend...${NC}"
if [ -f /tmp/backend.pid ]; then
    BACKEND_PID=$(cat /tmp/backend.pid)
    if ps -p $BACKEND_PID > /dev/null 2>&1; then
        kill $BACKEND_PID
        echo -e "${GREEN}✅ Backend stopped (PID: $BACKEND_PID)${NC}"
    else
        echo -e "${YELLOW}⚠️  Backend process not found${NC}"
    fi
    rm /tmp/backend.pid
else
    # Try to find and kill uvicorn processes
    pkill -f "uvicorn app.main:app" && echo -e "${GREEN}✅ Backend stopped${NC}" || echo -e "${YELLOW}⚠️  No backend process found${NC}"
fi

# Stop frontend
echo -e "${BLUE}Stopping frontend...${NC}"
if [ -f /tmp/frontend.pid ]; then
    FRONTEND_PID=$(cat /tmp/frontend.pid)
    if ps -p $FRONTEND_PID > /dev/null 2>&1; then
        kill $FRONTEND_PID
        echo -e "${GREEN}✅ Frontend stopped (PID: $FRONTEND_PID)${NC}"
    else
        echo -e "${YELLOW}⚠️  Frontend process not found${NC}"
    fi
    rm /tmp/frontend.pid
else
    # Try to find and kill vite processes
    pkill -f "vite" && echo -e "${GREEN}✅ Frontend stopped${NC}" || echo -e "${YELLOW}⚠️  No frontend process found${NC}"
fi

# Ask about PostgreSQL
echo ""
echo -e "${BLUE}PostgreSQL container is still running.${NC}"
read -p "Do you want to stop PostgreSQL too? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${BLUE}Stopping PostgreSQL...${NC}"
    docker-compose -f /Users/andrewweeks/repos/builder_agent/docker-compose.yml stop
    echo -e "${GREEN}✅ PostgreSQL stopped${NC}"
else
    echo -e "${BLUE}ℹ️  PostgreSQL left running${NC}"
fi

# Ask about Ollama
echo ""
echo -e "${BLUE}Ollama may still be running.${NC}"
read -p "Do you want to stop Ollama too? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${BLUE}Stopping Ollama...${NC}"
    pkill -f "ollama serve" && echo -e "${GREEN}✅ Ollama stopped${NC}" || echo -e "${YELLOW}⚠️  Ollama was not running${NC}"
else
    echo -e "${BLUE}ℹ️  Ollama left running${NC}"
fi

echo ""
echo -e "${GREEN}======================================"
echo -e "✅ Services stopped!"
echo -e "======================================${NC}"
echo ""
echo -e "${BLUE}To start again, run: ./run.sh${NC}"



