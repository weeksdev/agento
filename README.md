# Multi-Agent Chat Platform

A full-stack platform for human-agent and agent-agent communication with support for multiple LLM providers including local models via Ollama.

## ⚡ Quick Start

```bash
./run.sh    # Start everything and open browser
./stop.sh   # Stop all services
```

**That's it!** See [QUICKSTART.md](QUICKSTART.md) for details.

## Features

- 💬 **Human-to-Agent Chat** - Interactive conversations with AI agents
- 🤖 **Agent-to-Agent Communication** - Agents can communicate with each other
- 👥 **Team Chat** - Collaborate with multiple agents using @mentions
- 🎨 **Custom Agent Creator** - Design your own AI agents with unique personalities
- 🏗️ **Predesigned Agent Teams** - Ready-to-use agents for software development (Planner, Code_Monkey, Tester, Comedian)
- 🔄 **Real-time Updates** - WebSocket-based live chat updates
- 🎯 **Multi-Provider Support** - OpenAI, Anthropic, Claude, or local models via Ollama
- 🛠️ **Extensible Tools** - Easy to add custom function calling capabilities
- 📊 **Conversation History** - Persistent message storage
- 🖥️ **Modern UI** - Beautiful React + Tailwind interface

## Tech Stack

### Backend
- **FastAPI** - High-performance Python API framework
- **LiteLLM** - Unified interface for 100+ LLM providers
- **PostgreSQL** - Robust database for conversation storage
- **SQLAlchemy** - ORM for database operations
- **WebSockets** - Real-time bidirectional communication

### Frontend
- **React** + **TypeScript** - Modern, type-safe UI
- **Vite** - Lightning-fast build tool
- **Tailwind CSS** - Utility-first styling
- **Zustand** - Lightweight state management
- **React Query** - Server state management

## Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **Docker Desktop** (for PostgreSQL)
- **Ollama** (for local LLM support)

## Setup Instructions

### 1. Install Ollama (for local LLM)

```bash
# On macOS
brew install ollama

# Start Ollama service
ollama serve

# In a new terminal, pull a model
ollama pull llama3

# Or pull other available coding models (verified from ollama.com/library)
ollama pull yi-coder        # Yi Coder 9B - supports 52 languages, 128K context
ollama pull codellama       # Meta's Code Llama - specialized for code
ollama pull deepseek-coder  # DeepSeek Coder - advanced coding model
ollama pull qwen2.5-coder   # Qwen 2.5 Coder - powerful multilingual coder
ollama pull starcoder2      # StarCoder2 by BigCode
ollama pull llama2          # Llama 2 - general purpose
ollama pull mistral         # Mistral - general purpose
```

### 2. Start PostgreSQL

```bash
# From project root
docker-compose up -d

# Verify it's running
docker ps
```

### 3. Setup Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from .env.example)
cp .env.example .env

# The database will auto-initialize on first run
# Start the server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at: http://localhost:8000
API docs: http://localhost:8000/docs

### 4. Setup Frontend

```bash
# In a new terminal
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at: http://localhost:5173

## Usage

### Quick Start

1. **Open the app** at http://localhost:5173
2. **Select an agent** from the sidebar (you'll need to create one first)
3. **Click "New Chat"** to start a conversation
4. **Type your message** and press Enter

### 🏗️ Using Predesigned Agent Teams

We've created specialized agents for software development collaboration! Create them with:

```bash
cd scripts
python create_dev_team_agents.py
```

This creates:
- **🏗️ Planner** - Strategic architect & project manager (with memory, data, time tools)
- **💻 Code_Monkey** - Implementation engineer (with filesystem, data, memory, web tools)
- **🧪 Tester** - QA specialist (with filesystem, system, data, memory, web tools)
- **🎭 Comedian** - Team morale booster (pure conversation)
- **🎓 Professor** - Analytical expert (with memory, data, web tools)
- **🎉 Buddy** - Enthusiastic cheerleader (pure conversation)

**Example Development Flow:**
```
1. User: "Build a login system"
2. Planner: Analyzes → Creates architecture → Assigns tasks
3. Code_Monkey: Implements code → Creates files
4. Tester: Reviews code → Runs tests → Reports issues
5. Comedian: Keeps morale high! 🎉
```

**Quick References:**
- 📘 [Predesigned Agents Guide](PREDESIGNED_AGENTS.md) - Complete documentation
- 📋 [Quick Reference Card](QUICK_REFERENCE_AGENTS.md) - Cheat sheet
- 👥 [Team Chat Guide](TEAM_CHAT_QUICKSTART.md) - Using multiple agents

### Creating Your First Agent

You can create agents via the API:

```bash
curl -X POST http://localhost:8000/api/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Helpful Assistant",
    "model": "ollama/llama2",
    "system_prompt": "You are a helpful AI assistant. Be concise and friendly."
  }'
```

Or use the API docs at http://localhost:8000/docs

### Available Models

#### Local (via Ollama)
- `ollama/llama2` - General purpose
- `ollama/mistral` - Fast and capable
- `ollama/codellama` - Code-focused
- `ollama/neural-chat` - Conversational

#### Cloud (requires API keys)
- `gpt-4` - OpenAI GPT-4
- `gpt-3.5-turbo` - OpenAI GPT-3.5
- `claude-3-sonnet` - Anthropic Claude 3
- `claude-3-opus` - Anthropic Claude 3 Opus

To use cloud models, add API keys to `backend/.env`:

```bash
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

### Agent-to-Agent Communication

Agents can communicate with each other via the API:

```bash
curl -X POST http://localhost:8000/api/agents/message \
  -H "Content-Type: application/json" \
  -d '{
    "from_agent_id": "agent-1-uuid",
    "to_agent_id": "agent-2-uuid",
    "message": "Can you help me analyze this data?",
    "context": {}
  }'
```

These conversations appear in the UI and can be viewed in real-time!

## Project Structure

```
builder_agent/
├── documentation/
│   └── SPECIFICATION.md          # Complete technical specification
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Database setup
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── websocket_manager.py # WebSocket handler
│   │   ├── llm/
│   │   │   ├── client.py        # LiteLLM integration
│   │   │   └── tools.py         # Function definitions
│   │   ├── services/            # Business logic
│   │   └── routers/             # API endpoints
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── hooks/               # Custom hooks (WebSocket)
│   │   ├── lib/                 # API client
│   │   ├── store/               # State management
│   │   ├── types/               # TypeScript types
│   │   ├── App.tsx              # Main app
│   │   └── main.tsx             # Entry point
│   ├── package.json
│   └── vite.config.ts
├── docker-compose.yml           # PostgreSQL container
└── README.md
```

## API Endpoints

### Chat
- `POST /api/chat/message` - Send a message and get AI response

### Conversations
- `GET /api/conversations` - List all conversations
- `POST /api/conversations` - Create new conversation
- `GET /api/conversations/{id}` - Get conversation details
- `GET /api/conversations/{id}/messages` - Get conversation messages

### Agents
- `GET /api/agents` - List all agents
- `POST /api/agents` - Create new agent
- `GET /api/agents/{id}` - Get agent details
- `POST /api/agents/message` - Agent-to-agent communication

### Users
- `GET /api/users` - List all users
- `POST /api/users` - Create new user
- `GET /api/users/{id}` - Get user details

### LLM
- `GET /api/llm/models` - List available LLM models

### WebSocket
- `WS /ws/{conversation_id}` - Real-time conversation updates

## Configuration

### Backend (.env)

```bash
# Database
DATABASE_URL=postgresql://admin:password@localhost:5432/chatbot

# LLM Configuration
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=ollama/llama2

# Available Models (verified from ollama.com/library)
# Ollama coding models: ollama/yi-coder, ollama/codellama, ollama/deepseek-coder, 
#                       ollama/qwen2.5-coder, ollama/starcoder2
# Ollama general: ollama/llama3, ollama/llama2
# Cloud models: gpt-4, gpt-3.5-turbo, gpt-4-turbo, claude-3-opus-20240229, 
#               claude-3-sonnet-20240229, claude-3-5-sonnet-20241022

# Optional: Cloud providers
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Server
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

### Frontend (.env)

```bash
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## Development

### Backend

```bash
cd backend
source venv/bin/activate

# Run with auto-reload
uvicorn app.main:app --reload

# Run tests (when implemented)
pytest
```

### Frontend

```bash
cd frontend

# Development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint
npm run lint
```

## Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
killall ollama
ollama serve
```

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps

# View logs
docker logs chatbot_postgres

# Restart
docker-compose restart
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill it
kill -9 <PID>
```

## Adding Custom Tools

Edit `backend/app/llm/tools.py`:

```python
def get_available_tools() -> List[Dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": "my_custom_tool",
                "description": "Description of what it does",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "param1": {
                            "type": "string",
                            "description": "Parameter description"
                        }
                    },
                    "required": ["param1"]
                }
            }
        }
    ]

def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> Any:
    if tool_name == "my_custom_tool":
        # Your implementation
        return {"result": "..."}
```

## Production Deployment

See [SPECIFICATION.md](documentation/SPECIFICATION.md) for detailed deployment guidance.

Key considerations:
- Use production-grade WSGI server (gunicorn)
- Set up proper environment variables
- Enable HTTPS
- Use managed PostgreSQL
- Add authentication/authorization
- Set up monitoring and logging

## License

MIT License - feel free to use this for your projects!

## Contributing

Contributions welcome! Please read the specification document first.

## Support

### Documentation
- 📖 [Full Specification](documentation/SPECIFICATION.md) - Technical details
- 🏗️ [Predesigned Agents Guide](PREDESIGNED_AGENTS.md) - Agent templates & usage
- 📋 [Quick Reference Card](QUICK_REFERENCE_AGENTS.md) - Cheat sheet
- 👥 [Team Chat Quickstart](TEAM_CHAT_QUICKSTART.md) - Multi-agent collaboration
- 🛠️ [Toolset Guide](documentation/TOOLSET_USAGE_GUIDE.md) - Available tools
- 🎯 [Agent Creator Guide](AGENT_CREATOR_GUIDE.md) - Creating custom agents

### Issues & Questions
- 🐛 Issues: Create a GitHub issue
- 💬 Questions: Open a discussion

---

Built with ❤️ using FastAPI, React, and LiteLLM

