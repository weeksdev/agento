# 🚀 Quick Start Guide

## ✅ Status

Your Multi-Agent Chat Platform is ready to run!

- ✅ PostgreSQL is running
- ✅ Ollama is running with llama3 model
- ✅ Database is initialized and seeded
- ✅ Backend dependencies installed
- ✅ Demo user created: `demo_user`
- ✅ Llama 3 Assistant agent created

## 🎯 Start the Application

### Option 1: One-Click Start (Recommended) 🚀

```bash
cd /Users/andrewweeks/repos/builder_agent
./run.sh
```

This will:
- ✅ Start PostgreSQL (if not running)
- ✅ Start Ollama (if not running)
- ✅ Start the backend server
- ✅ Start the frontend server
- ✅ Open your browser automatically

**To stop all services:**
```bash
./stop.sh
```

### Option 2: Manual Start

**Terminal 1: Start Backend**

```bash
cd /Users/andrewweeks/repos/builder_agent/backend
source venv/bin/activate
python -m uvicorn app.main:app --reload
```

Backend will be available at: **http://localhost:8000**
API docs at: **http://localhost:8000/docs**

**Terminal 2: Start Frontend**

```bash
cd /Users/andrewweeks/repos/builder_agent/frontend
npm run dev
```

Frontend will be available at: **http://localhost:5173**

## 🎉 Use the Application

1. Open **http://localhost:5173** in your browser
2. The app will automatically log you in as `demo_user`
3. Select **"Llama 3 Assistant"** from the sidebar
4. Click **"+ New Chat"** to start a conversation
5. Type your message and press Enter!

## 📊 What You Can Do

- **Chat with AI**: Have conversations with the Llama 3 model running locally
- **View History**: See all your past conversations in the list
- **Real-time Updates**: Watch messages stream in real-time
- **Multiple Conversations**: Create multiple chat sessions

## 🛠️ Advanced Usage

### Add More Agents

```bash
curl -X POST http://localhost:8000/api/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Code Helper",
    "model": "ollama/codellama",
    "system_prompt": "You are an expert programming assistant."
  }'
```

### View API Documentation

Open **http://localhost:8000/docs** to see all available endpoints and try them out!

### Pull More Models

```bash
# Pull other Ollama models
ollama pull mistral
ollama pull codellama
ollama pull neural-chat

# Then create agents for them via the API
```

## 🔧 Troubleshooting

### Backend won't start?
- Make sure PostgreSQL is running: `docker ps`
- Check if port 8000 is available: `lsof -i :8000`

### Frontend won't start?
- Install dependencies first: `cd frontend && npm install`
- Check if port 5173 is available: `lsof -i :5173`

### Ollama not working?
- Check if it's running: `curl http://localhost:11434/api/tags`
- Restart it: `killall ollama && ollama serve`

### Database issues?
- Restart PostgreSQL: `docker-compose restart`
- Check logs: `docker logs chatbot_postgres`

## 📚 Learn More

- Full documentation: `documentation/SPECIFICATION.md`
- README: `README.md`
- API docs: http://localhost:8000/docs

## 🎊 Enjoy!

You're all set! Start chatting with your local AI assistant.

