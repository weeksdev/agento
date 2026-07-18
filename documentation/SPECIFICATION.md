# Multi-Agent Chat Platform - Technical Specification

**Version:** 1.0.0  
**Date:** December 28, 2025  
**Status:** Implementation Phase

---

## 1. Executive Summary

A full-stack multi-agent chat platform that enables:
- Human-to-Agent communication
- Agent-to-Agent communication
- Real-time viewing of all conversations
- Support for multiple LLM providers (OpenAI, Anthropic, local models via Ollama)
- Extensible tool/function calling system

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────┐
│   Browser   │ ←──WebSocket + REST──→ ┌──────────────┐
│  (React UI) │                         │   FastAPI    │
└─────────────┘                         │   Backend    │
                                        └──────┬───────┘
                                               │
                               ┌───────────────┼───────────────┐
                               │               │               │
                         ┌─────▼─────┐   ┌────▼────┐   ┌──────▼──────┐
                         │ PostgreSQL │   │ LiteLLM │   │  WebSocket  │
                         │  Database  │   │ Client  │   │   Manager   │
                         └────────────┘   └────┬────┘   └─────────────┘
                                               │
                               ┌───────────────┼───────────────┐
                               │               │               │
                         ┌─────▼─────┐   ┌────▼────┐   ┌──────▼──────┐
                         │  OpenAI   │   │  Claude │   │   Ollama    │
                         │    API    │   │   API   │   │   (Local)   │
                         └───────────┘   └─────────┘   └─────────────┘
```

### 2.2 Component Overview

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | React + TypeScript + Vite | User interface |
| Backend API | FastAPI | REST API + WebSocket server |
| Database | PostgreSQL | Persistent storage |
| ORM | SQLAlchemy | Database abstraction |
| LLM Client | LiteLLM | Multi-provider LLM abstraction |
| Styling | Tailwind CSS | UI styling |
| Containerization | Docker Compose | Local development environment |

---

## 3. Data Model

### 3.1 Database Schema

#### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Agents Table
```sql
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,  -- e.g., "gpt-4", "ollama/llama2"
    system_prompt TEXT,
    api_key VARCHAR(255),  -- For agent authentication
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Conversations Table
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255),
    conversation_type VARCHAR(20) CHECK (conversation_type IN ('human_agent', 'agent_agent', 'multi_party')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Participants Table
```sql
CREATE TABLE participants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    participant_type VARCHAR(10) CHECK (participant_type IN ('user', 'agent')),
    participant_id UUID NOT NULL,  -- References users.id or agents.id
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(conversation_id, participant_type, participant_id)
);
```

#### Messages Table
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    sender_type VARCHAR(10) CHECK (sender_type IN ('user', 'agent', 'system')),
    sender_id UUID,  -- References users.id or agents.id
    role VARCHAR(20) CHECK (role IN ('user', 'assistant', 'system', 'function')),
    content TEXT NOT NULL,
    metadata JSONB,  -- For tool calls, function results, etc.
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_conversation_created (conversation_id, created_at)
);
```

### 3.2 Entity Relationships

```
users 1──────┐
             ├──→ * participants * ←─┐
agents 1─────┘                       │
                                     │
conversations 1 ←────────────────────┘
      │
      └──→ * messages
```

---

## 4. API Specification

### 4.1 REST Endpoints

#### Chat Endpoints

**POST /api/chat/message**
- Send a message in a conversation
- Request:
  ```json
  {
    "conversation_id": "uuid",
    "content": "Hello, agent!",
    "sender_type": "user",
    "sender_id": "uuid"
  }
  ```
- Response: Message object + AI response

**GET /api/conversations**
- List all conversations (with filters)
- Query params: `participant_id`, `type`, `limit`, `offset`

**GET /api/conversations/{id}/messages**
- Get message history for a conversation

**POST /api/conversations**
- Create a new conversation
- Request:
  ```json
  {
    "title": "Chat with Agent",
    "participants": [
      {"type": "user", "id": "uuid"},
      {"type": "agent", "id": "uuid"}
    ]
  }
  ```

#### Agent Endpoints

**GET /api/agents**
- List available agents

**POST /api/agents**
- Create a new agent
- Request:
  ```json
  {
    "name": "Research Assistant",
    "model": "ollama/llama2",
    "system_prompt": "You are a helpful research assistant."
  }
  ```

**POST /api/agents/message**
- Agent-to-agent communication endpoint
- Requires agent API key authentication
- Request:
  ```json
  {
    "from_agent_id": "uuid",
    "to_agent_id": "uuid",
    "message": "Can you analyze this data?",
    "context": {}
  }
  ```

### 4.2 WebSocket Protocol

**Connection:** `ws://localhost:8000/ws/{conversation_id}`

**Message Types:**

1. **Client → Server: Send Message**
   ```json
   {
     "type": "message",
     "content": "Hello!",
     "sender_type": "user",
     "sender_id": "uuid"
   }
   ```

2. **Server → Client: New Message**
   ```json
   {
     "type": "message",
     "message_id": "uuid",
     "sender_type": "agent",
     "sender_id": "uuid",
     "sender_name": "Agent A",
     "content": "Hello! How can I help?",
     "created_at": "2025-12-28T10:00:00Z"
   }
   ```

3. **Server → Client: Streaming Token**
   ```json
   {
     "type": "stream",
     "message_id": "uuid",
     "token": "Hello",
     "is_complete": false
   }
   ```

4. **Server → Client: Typing Indicator**
   ```json
   {
     "type": "typing",
     "sender_type": "agent",
     "sender_id": "uuid",
     "is_typing": true
   }
   ```

---

## 5. LLM Integration

### 5.1 LiteLLM Configuration

**Supported Models:**

| Provider | Model String | Use Case |
|----------|-------------|----------|
| OpenAI | `gpt-4`, `gpt-3.5-turbo` | Production |
| Anthropic | `claude-3-sonnet`, `claude-3-opus` | Production |
| Ollama | `ollama/llama2`, `ollama/mistral` | Local development |
| Ollama | `ollama/codellama`, `ollama/neural-chat` | Specialized tasks |

**Environment Variables:**
```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Ollama (local)
OLLAMA_BASE_URL=http://localhost:11434
```

### 5.2 Function Calling Architecture

**Tool Definition Format:**
```python
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get current weather for a location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City name"
                }
            },
            "required": ["location"]
        }
    }
}
```

**Tool Execution Flow:**
1. LLM decides to call a function
2. Backend executes function
3. Result sent back to LLM
4. LLM generates final response
5. Response streamed to client

---

## 6. Frontend Specification

### 6.1 Component Hierarchy

```
App
├── Layout
│   ├── Sidebar
│   │   ├── ConversationList
│   │   │   └── ConversationItem (*)
│   │   └── FilterControls
│   └── MainContent
│       ├── ChatWindow
│       │   ├── ChatHeader
│       │   ├── MessageList
│       │   │   └── MessageBubble (*)
│       │   └── ChatInput
│       └── EmptyState
└── Modals
    ├── NewConversationModal
    └── AgentSelectorModal
```

### 6.2 State Management

**Global State (Zustand):**
- Current user
- Active conversation
- WebSocket connection status
- Available agents

**Server State (React Query):**
- Conversation list
- Message history
- Agent list

### 6.3 Real-time Updates

**WebSocket Hook:**
```typescript
const useWebSocket = (conversationId: string) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  
  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/${conversationId}`);
    // Handle connection, messages, errors
  }, [conversationId]);
  
  return { messages, isConnected, sendMessage };
};
```

---

## 7. Deployment & Development

### 7.1 Local Development Setup

**Prerequisites:**
- Python 3.11+
- Node.js 20+
- Docker Desktop
- Ollama (for local LLM)

**Setup Steps:**
1. Install Ollama: `brew install ollama`
2. Pull model: `ollama pull llama2`
3. Start services: `docker-compose up -d`
4. Run backend: `cd backend && uvicorn app.main:app --reload`
5. Run frontend: `cd frontend && npm run dev`

### 7.2 Docker Compose Configuration

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: chatbot
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
```

### 7.3 Environment Variables

**Backend (.env):**
```
DATABASE_URL=postgresql://admin:password@localhost:5432/chatbot
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=ollama/llama2
CORS_ORIGINS=http://localhost:5173
```

**Frontend (.env):**
```
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

---

## 8. Security Considerations

### 8.1 Authentication & Authorization

**Phase 1 (MVP):** Simple API key for agents, no user auth  
**Phase 2:** JWT tokens for users, OAuth2 for agents  
**Phase 3:** Role-based access control (RBAC)

### 8.2 Data Privacy

- Messages stored encrypted at rest (future)
- Conversation visibility controls
- Agent API keys hashed
- Rate limiting on endpoints

---

## 9. Testing Strategy

### 9.1 Backend Tests

- Unit tests: Business logic, LLM client
- Integration tests: API endpoints, WebSocket
- E2E tests: Full conversation flow

### 9.2 Frontend Tests

- Component tests: React Testing Library
- Integration tests: User flows
- E2E tests: Playwright

---

## 10. Future Enhancements

### 10.1 Phase 2 Features
- [ ] User authentication (JWT)
- [ ] Message reactions and threading
- [ ] File upload and sharing
- [ ] Voice input/output
- [ ] Conversation search

### 10.2 Phase 3 Features
- [ ] Multi-agent orchestration
- [ ] Custom tool marketplace
- [ ] Analytics dashboard
- [ ] Conversation replay/branching
- [ ] Mobile app (React Native)

### 10.3 Scalability
- [ ] Redis for caching and pub/sub
- [ ] Message queue (RabbitMQ/Kafka)
- [ ] Horizontal scaling with load balancer
- [ ] Separate WebSocket servers
- [ ] CDN for frontend assets

---

## 11. Success Metrics

### 11.1 MVP Success Criteria

✅ User can chat with local Ollama model  
✅ Messages persist in database  
✅ Real-time updates via WebSocket  
✅ Agent can call another agent  
✅ UI displays all conversations  
✅ Response time < 2s for chat messages  
✅ Support streaming responses  

### 11.2 Performance Targets

- API response time: < 100ms (non-LLM)
- WebSocket latency: < 50ms
- LLM first token: < 500ms
- Database query time: < 50ms
- Frontend bundle size: < 500KB

---

## 12. Development Timeline

### Week 1: MVP Core
- Day 1-2: Backend setup, database, basic API
- Day 3-4: Frontend setup, basic chat UI
- Day 5: WebSocket integration
- Day 6-7: Testing and polish

### Week 2: Agent Features
- Day 1-2: Agent-to-agent communication
- Day 3-4: Tool/function calling system
- Day 5-6: Advanced UI features
- Day 7: Documentation and deployment

---

## Appendix A: Technology Justification

### Why FastAPI?
- Native async/await support
- Automatic OpenAPI docs
- WebSocket support
- Type hints with Pydantic
- Fast performance

### Why LiteLLM?
- 100+ provider support
- Unified function calling
- Easy provider switching
- Local model support
- Active development

### Why React?
- Component reusability
- Large ecosystem
- TypeScript support
- Performance optimizations
- Developer experience

### Why PostgreSQL?
- Reliable and mature
- JSONB for flexible data
- Strong consistency
- Great ORM support
- Scalable

---

## Appendix B: API Examples

### Complete Conversation Flow

```python
# 1. Create a conversation
POST /api/conversations
{
  "participants": [
    {"type": "user", "id": "user-123"},
    {"type": "agent", "id": "agent-456"}
  ]
}
→ Returns conversation_id

# 2. Connect WebSocket
ws://localhost:8000/ws/{conversation_id}

# 3. Send message
WS → {"type": "message", "content": "Hello!", "sender_type": "user", "sender_id": "user-123"}

# 4. Receive streaming response
WS ← {"type": "typing", "sender_type": "agent", "is_typing": true}
WS ← {"type": "stream", "token": "Hello", "is_complete": false}
WS ← {"type": "stream", "token": "!", "is_complete": false}
WS ← {"type": "stream", "token": "", "is_complete": true}
```

---

**End of Specification**



