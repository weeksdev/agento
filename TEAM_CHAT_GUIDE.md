# Team Chat with @Mentions - Implementation Guide

## 🎉 Feature Overview

Team Chat allows you to create collaborative conversations with multiple AI agents where you can use @mentions to direct questions to specific agents. Only mentioned agents will respond, making it efficient and organized.

## ✨ Key Features

1. **@Mention System** - Use `@AgentName` to call specific agents
2. **Multi-Agent Collaboration** - Add multiple agents to one conversation
3. **Sequential Responses** - Agents respond one after another for clear conversations
4. **Team Context** - Each agent sees full conversation history
5. **Autocomplete** - Type `@` to get agent suggestions
6. **Visual Attribution** - Each agent has a unique color and clearly labeled responses

## 🚀 How to Use

### Creating a Team Chat

1. Click **"👥 New Team Chat"** button in the sidebar
2. Enter a team name (e.g., "Development Team")
3. Select agents you want in the team (check multiple boxes)
4. Click **"Create Team Chat"**

### Chatting with the Team

```
Example messages:

1. Mention one agent:
   "@CodeLlama can you help me write a Python function?"
   
2. Mention multiple agents:
   "@CodeLlama @DeepSeek what do you both think about this approach?"
   
3. No mentions (no responses):
   "Just sharing an update on the project"
```

### @Mention Syntax

- **Exact match**: `@CodeLlama` or `@Code`
- **Fuzzy match**: `@code` or `@llama`
- **Case insensitive**: `@CODELLAMA` works too
- **User mention**: `@user` (refers to you)

## 📋 API Endpoints

### Create Team Chat
```bash
POST /api/team-chat
{
  "title": "My Dev Team",
  "agent_ids": ["agent-id-1", "agent-id-2"],
  "user_id": "user-id"
}
```

### Send Team Message
```bash
POST /api/team-chat/{conversation_id}/message
{
  "content": "@CodeLlama help me with this code",
  "user_id": "user-id"
}
```

### Get Team Messages
```bash
GET /api/team-chat/{conversation_id}/messages
```

### Get Team Participants
```bash
GET /api/team-chat/{conversation_id}/participants
```

### List User's Team Chats
```bash
GET /api/team-chat/list?user_id={user_id}
```

## 🏗️ Technical Architecture

### Backend Components

1. **Message Parser** (`app/utils/message_parser.py`)
   - Extracts @mentions using regex
   - Resolves mentions to agent objects
   - Builds team context for agents
   - Validates mention limits

2. **Team Chat Service** (`app/services/team_chat_service.py`)
   - Creates team chats
   - Processes messages and orchestrates agent responses
   - Manages conversation history
   - Sequential agent response generation

3. **API Endpoints** (`app/routers/team_chat.py`)
   - RESTful API for team chat operations
   - Request validation with Pydantic
   - Error handling and responses

4. **Database Models**
   - `conversation_type = 'team_chat'`
   - Uses existing Participants table for multiple agents
   - Messages table tracks all conversations

### Frontend Components

1. **CreateTeamChatModal** - UI for creating teams
2. **TeamChatWindow** - Main chat interface with:
   - @mention autocomplete
   - Agent color coding
   - Participant sidebar
   - Message attribution
3. **Updated App.tsx** - Integrates team chat functionality
4. **Updated Sidebar** - New team chat button

## 💡 Example Use Cases

### 1. Code Review Team
```
Agents: CodeLlama, DeepSeek Coder, Yi Coder

User: "@CodeLlama please review this function"
CodeLlama: [Reviews code]

User: "@DeepSeek do you agree with @CodeLlama's suggestions?"
DeepSeek: [Responds with opinion]
```

### 2. Problem Solving Team
```
Agents: Llama 3, DeepSeek, Qwen 2.5 Coder

User: "@Llama3 what's the best approach for this problem?"
Llama3: [Suggests approach]

User: "@DeepSeek @Qwen what do you think?"
DeepSeek: [Alternative view]
Qwen: [Additional insights]
```

### 3. Learning Team
```
Agents: Yi Coder, Code Llama

User: "@YiCoder explain async/await in JavaScript"
Yi Coder: [Explains concept]

User: "@CodeLlama can you show an example?"
CodeLlama: [Provides code example]
```

## ⚙️ Configuration

### Mention Limits
Default: 5 agents per message (configurable in `MentionValidator`)

### Agent Response
- **Sequential Processing**: Agents respond one after another
- **Full Context**: Each agent sees complete conversation history
- **Timeouts**: 60s per agent response (configurable)

### WebSocket Support
- Real-time message broadcasting to all participants
- Agent typing indicators
- Message delivery confirmation

## 🧪 Testing the Feature

### Manual Test Flow

1. **Setup**
   ```bash
   # Ensure agents are available
   curl http://localhost:8000/api/agents
   
   # Check user exists
   curl http://localhost:8000/api/users
   ```

2. **Create Team Chat**
   ```bash
   curl -X POST http://localhost:8000/api/team-chat \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Test Team",
       "agent_ids": ["agent-id-1", "agent-id-2"],
       "user_id": "user-id"
     }'
   ```

3. **Send Message with @Mention**
   ```bash
   curl -X POST http://localhost:8000/api/team-chat/{conv-id}/message \
     -H "Content-Type: application/json" \
     -d '{
       "content": "@CodeLlama help me!",
       "user_id": "user-id"
     }'
   ```

4. **Verify Response**
   ```bash
   curl http://localhost:8000/api/team-chat/{conv-id}/messages
   ```

### Frontend Test

1. Open http://localhost:5173
2. Click "👥 New Team Chat"
3. Select 2-3 agents
4. Create team chat
5. Send message: "@CodeLlama hello!"
6. Verify CodeLlama responds
7. Test autocomplete by typing "@"

## 🐛 Troubleshooting

### Agent Not Responding
- Check that agent was mentioned with `@`
- Verify agent name spelling
- Check backend logs for errors

### Autocomplete Not Working
- Make sure you're in a team chat (not 1-on-1)
- Type `@` and start typing agent name
- Press Escape to close suggestions

### Message Not Sending
- Check network tab for API errors
- Verify user_id is correct
- Check backend logs

## 📊 Performance Considerations

1. **Response Time**: Sequential processing means total time = sum of all agent response times
2. **Context Size**: Large conversations may hit token limits
3. **Concurrent Users**: WebSocket connections scale with user count

### Optimizations

- Consider parallel processing for independent agent responses
- Implement conversation summarization for long chats
- Add response caching for similar queries

## 🔮 Future Enhancements

- [ ] Agent-to-agent mentions (agents can @mention other agents)
- [ ] @everyone mention (all agents respond)
- [ ] Response prioritization
- [ ] Parallel agent processing option
- [ ] Conversation branching
- [ ] Agent voting/consensus features
- [ ] Export team chat transcripts
- [ ] Team chat templates

## 📚 Code Structure

```
backend/
├── app/
│   ├── utils/
│   │   └── message_parser.py       # @mention parsing
│   ├── services/
│   │   └── team_chat_service.py   # Business logic
│   ├── routers/
│   │   └── team_chat.py           # API endpoints
│   ├── models.py                   # Added team_chat type
│   └── schemas.py                  # New schemas

frontend/
├── src/
│   ├── components/
│   │   ├── CreateTeamChatModal.tsx # Team creation
│   │   ├── TeamChatWindow.tsx      # Main UI
│   │   └── Sidebar.tsx             # Added button
│   ├── lib/
│   │   └── api.ts                  # New API functions
│   └── App.tsx                      # Integration

scripts/
└── migrate_team_chat.py             # Database migration
```

## ✅ Completion Checklist

- [x] Database migration for team_chat type
- [x] Message parser with @mention support
- [x] Team chat service with orchestration
- [x] API endpoints for all operations
- [x] WebSocket broadcast support
- [x] Frontend modal for team creation
- [x] Team chat window with @mention UI
- [x] Autocomplete for @mentions
- [x] Sidebar integration
- [x] Message attribution and coloring
- [x] Participant sidebar
- [x] Documentation

## 🎓 Key Learnings

1. **Sequential vs Parallel**: Started with sequential to avoid race conditions
2. **Fuzzy Matching**: Makes @mentions more forgiving
3. **Team Context**: Critical for agents to understand their role
4. **Visual Design**: Color coding and attribution improve UX significantly

## 🙏 Credits

Implemented following Option 1: Mention-Based Sequential Processing approach.

---

**Version**: 1.0.0  
**Date**: December 28, 2024  
**Status**: ✅ Complete and Ready for Testing

