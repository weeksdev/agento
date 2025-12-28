# 🚀 Team Chat Quick Start Guide

## Try It Now! (5 Minutes)

### Step 1: Verify Everything is Running ✓

```bash
# Check backend
curl http://localhost:8000/health
# Should return: {"status":"healthy"}

# Check frontend
# Open browser: http://localhost:5173
```

### Step 2: Create Your First Team Chat 👥

1. **Open the app**: http://localhost:5173
2. **Click**: Green "👥 New Team Chat" button in the sidebar
3. **Enter name**: "My Dev Team"
4. **Select agents**: Check boxes for:
   - Yi Coder 9B
   - Code Llama
   - DeepSeek Coder
5. **Click**: "Create Team Chat"

### Step 3: Chat with Your Team 💬

Try these example messages:

```
1. Single agent:
   "@CodeLlama can you write a Python function to calculate fibonacci numbers?"

2. Multiple agents:
   "@YiCoder @DeepSeek what's the best way to handle async operations in JavaScript?"

3. Follow-up:
   "@CodeLlama thanks! Can you optimize that code?"
```

### Step 4: See the Magic ✨

Watch as:
- Type `@` and see autocomplete suggestions
- Only mentioned agents respond
- Each agent has a unique color
- Agents reference each other (e.g., "I agree with @CodeLlama")
- Full conversation context maintained

## Pro Tips 💡

### @Mention Shortcuts
- `@code` matches CodeLlama
- `@yi` matches Yi Coder
- `@deep` matches DeepSeek
- Case doesn't matter!

### Team Chat Best Practices

**✅ DO:**
- Mention specific agents for their expertise
- Use multiple agents for different perspectives
- Build on previous responses

**❌ DON'T:**
- Mention too many agents at once (max 5)
- Forget to use @ (no agents will respond!)
- Expect instant parallel responses (sequential is intentional)

## Example Workflows

### Code Review Workflow
```
You: "@CodeLlama here's my code: [paste code]"
CodeLlama: [Reviews code]

You: "@DeepSeek do you see any issues @CodeLlama missed?"
DeepSeek: [Additional review]

You: "@YiCoder can you refactor this based on their feedback?"
Yi Coder: [Refactored code]
```

### Learning Workflow
```
You: "@YiCoder explain how React hooks work"
Yi Coder: [Explains hooks]

You: "@CodeLlama show me a practical example"
CodeLlama: [Code example]

You: "@DeepSeek what are common pitfalls?"
DeepSeek: [Warnings and tips]
```

### Problem Solving Workflow
```
You: "@CodeLlama @DeepSeek @YiCoder: I need to optimize database queries. What approaches should I consider?"
[All three respond with different perspectives]

You: "@CodeLlama can you elaborate on your indexing suggestion?"
CodeLlama: [Detailed explanation]
```

## Troubleshooting

### "Nothing happens when I send a message"
- Did you use `@` before the agent name?
- Check if you spelled the name correctly
- Try typing `@` and selecting from autocomplete

### "Wrong agent responded"
- Check your spelling
- Use autocomplete to ensure correct name
- Names are case-insensitive but must match

### "Backend error"
- Check terminal for errors
- Ensure database migration ran: `python scripts/migrate_team_chat.py`
- Restart backend if needed

## View Your Team Chats

Switch between modes using the tabs in the conversation list:
- **1-on-1 Chats**: Traditional single agent conversations
- **Team Chats**: Your team conversations with multiple agents

## API Testing (Optional)

Want to test via API?

```bash
# Get available agents
curl http://localhost:8000/api/agents

# Create team chat
curl -X POST http://localhost:8000/api/team-chat \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Team",
    "agent_ids": ["<agent-id-1>", "<agent-id-2>"],
    "user_id": "<user-id>"
  }'

# Send message
curl -X POST http://localhost:8000/api/team-chat/<conversation-id>/message \
  -H "Content-Type: application/json" \
  -d '{
    "content": "@CodeLlama hello!",
    "user_id": "<user-id>"
  }'
```

## What to Expect

### Response Time
- Each agent takes 3-10 seconds (depending on model)
- Sequential processing = total time increases with more agents
- Example: 3 agents = 9-30 seconds total

### Context Awareness
- Agents see full conversation history
- They know who else is in the team
- They can reference other agents' responses

### Visual Features
- Each agent has a unique color
- Agent name and model shown clearly
- Timestamp on every message
- Participant sidebar shows team roster

## Next Steps

1. **Experiment**: Try different agent combinations
2. **Explore**: Test fuzzy matching with @mentions
3. **Learn**: See how agents build on each other's responses
4. **Document**: Check TEAM_CHAT_GUIDE.md for advanced features

## Need Help?

- Full guide: `TEAM_CHAT_GUIDE.md`
- Available models: `MODELS.md`
- API docs: http://localhost:8000/docs

---

**Ready to collaborate with your AI team? Let's go! 🚀**

