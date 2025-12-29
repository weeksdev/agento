# @everyone Mention Feature

## Overview
The `@everyone` mention allows users to quickly mention all agents in a team chat conversation, ensuring everyone receives and responds to the message.

## Usage

### In Team Chat
Simply type `@everyone` in your message to mention all agents:

```
@everyone what do you think about this approach?
```

### Autocomplete Support
When you type `@` in the message input, the mention suggestions will show:
- **@everyone** - Mention all agents (shown first)
- Individual agent names
- User names

### Example Scenarios

1. **Broadcast to all agents:**
   ```
   @everyone we need to review the security implementation
   ```

2. **Get consensus:**
   ```
   @everyone do we all agree on this architecture?
   ```

3. **Status updates:**
   ```
   @everyone the API is now deployed to staging
   ```

## Implementation Details

### Backend
- Location: `backend/app/utils/message_parser.py`
- The `resolve_agent_mentions()` function checks for "everyone" in mentions
- If found, it returns ALL agents in the conversation
- Case-insensitive: `@everyone`, `@Everyone`, `@EVERYONE` all work

### Frontend
- Location: `frontend/src/components/TeamChatWindow.tsx`
- `@everyone` appears at the top of mention suggestions
- Shows description: "Mention all agents"
- Highlighted in messages with primary color

### Behavior
- When `@everyone` is used, ALL agents in the team chat will respond
- Responses are generated sequentially
- The UI shows "[@Agent1, @Agent2 and @Agent3] are thinking..." during response generation
- Each agent responds with their unique perspective based on their system prompt

## Testing
Tests are available in `tests/test_everyone_mention.py` to verify:
- Mention extraction works correctly
- Case-insensitive matching
- All agents are resolved when @everyone is used

## Benefits
- **Efficiency**: No need to type multiple agent names
- **Completeness**: Ensures no agent is accidentally left out
- **Simplicity**: Easy to remember and use
- **Team Collaboration**: Encourages inclusive discussions

## UI Hints
The UI provides helpful hints about @everyone:
- Placeholder text: "Type @ to mention agents or @everyone for all..."
- Empty state: "Use '@everyone' to mention all agents"
- Input hint: "Use @AgentName to mention agents, @everyone for all"

