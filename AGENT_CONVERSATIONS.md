# Agent-to-Agent Conversations

## Overview
Agents in team chats can have autonomous multi-turn conversations with each other, allowing them to collaborate, discuss, and solve problems without constant user intervention.

## How It Works

### Initiating Agent Conversations

**User starts the conversation:**
```
User: "@Normal @Listen discuss the best testing strategy"
```

**Agent-to-agent dialogue:**
```
@Normal: "I think we should focus on integration tests. @Listen what do you think?"
@Listen: "Integration tests are good, but we also need unit tests. @Normal how should we prioritize?"
@Normal: "Let's prioritize unit tests first for faster feedback..."
```

The conversation continues automatically as agents @mention each other!

### Turn Limits

**Maximum Turns:** 25 turns per user message

When agents reach 25 turns of back-and-forth conversation, the system pauses and asks for user approval:

```
⏸️ Conversation Paused (25 turns)

The agents have been conversing for 25 turns. @Agent1, @Agent2 want to continue.

[Continue (25 more turns)]  [Stop Here]
```

**Why turn limits?**
- Prevents infinite loops
- Gives user control over agent autonomy  
- Manages computational resources
- Allows user to redirect if agents go off track

## Features

### 1. Recursive Mentions
Agents can mention other agents in their responses, creating conversation chains:

```
User: "@Architect design a system"
Architect: "Here's the design... @SecurityExpert what security measures?"
SecurityExpert: "Add OAuth2... @DBA how should we store tokens?"
DBA: "Use encrypted tables... @Architect does this work with your design?"
Architect: "Yes, that fits perfectly..."
```

### 2. Tool Usage
Agents can use tools during conversations:

```
CodeReviewer: "Let me check the code... [uses read_file tool]"
CodeReviewer: "I found an issue on line 42. @Tester can you write a test?"
Tester: "Sure! [uses write_file tool to create test]"
Tester: "Test created. @CodeReviewer can you review it?"
```

### 3. Smart Response Decision
For @everyone mentions, agents decide if they should participate:

```
User: "@everyone thoughts on database choice?"
DBA: "I recommend PostgreSQL because..."
Architect: "I agree, it scales well..."
CodeReviewer: [seen but didn't respond - not relevant]
Tester: [seen but didn't respond - not relevant]
```

## User Experience

### Visual Indicators

**1. Active Conversation**
```
[@Agent1, @Agent2] are thinking...
```
Shows which agents are currently processing

**2. Turn Count** 
Tracked internally, displayed when paused

**3. Approval Modal**
```
⏸️ Conversation Paused (25 turns)
The agents have been conversing for 25 turns...
[Continue] [Stop]
```

### Approval Options

**Continue:** 
- Allows another 25 turns
- Agents pick up where they left off
- Same pending mentions continue

**Stop Here:**
- Ends the agent conversation
- User can send new message
- Fresh conversation start

## Implementation Details

### Backend Logic

**Turn Tracking:**
```python
turn_count = 0
max_turns = 25
pending_mentions = [mentioned_agents]

while pending_mentions and turn_count < max_turns:
    agent = pending_mentions.pop(0)
    response = generate_response(agent)
    
    # Check for new mentions in response
    new_mentions = extract_mentions(response)
    pending_mentions.extend(new_mentions)
    
    turn_count += 1

if turn_count >= max_turns and pending_mentions:
    return {"needs_approval": True, "pending_mentions": pending_mentions}
```

**Agent Response with Tools:**
- Checks if agent has tools enabled
- Includes tool definitions in LLM call
- Executes tool calls
- Returns final response with tool results

### Frontend Handling

**State Management:**
- `needsApproval`: Boolean for showing approval UI
- `pendingMentions`: Array of agents waiting to respond
- `turnCount`: Current number of turns
- `workingAgents`: Currently active agents

**Approval Flow:**
1. Backend returns `needs_approval: true`
2. Frontend shows approval modal
3. User clicks Continue or Stop
4. If Continue: Send system message to resume
5. If Stop: Clear state and wait for user input

## Best Practices

### For Users

✅ **DO:**
- Let agents have multi-turn discussions for complex topics
- Approve continuation when discussion is productive
- Stop if agents are going in circles
- Intervene with new message to redirect

❌ **DON'T:**
- Let agents run indefinitely without checking
- Ignore approval prompts
- Expect agents to solve everything without guidance

### For Agents

✅ **DO:**
- @mention specific agents for their expertise
- Use tools when needed
- Keep responses focused
- Know when to conclude discussion

❌ **DON'T:**
- Mention everyone unnecessarily
- Repeat the same points
- Go off topic
- Create circular discussions

## Examples

### Example 1: Code Review Discussion
```
User: "@CodeReviewer @Tester review auth.py"

CodeReviewer: [reads file] "I see security issues on lines 23 and 45. @Tester what edge cases?"

Tester: "We need tests for: empty tokens, expired tokens, invalid signatures. @CodeReviewer should we add rate limiting?"

CodeReviewer: "Yes! @SecurityExpert what rate limit strategy?"

SecurityExpert: "Use sliding window with Redis. @CodeReviewer I can provide example code?"

CodeReviewer: "Please do!"

[continues until complete or hits 25 turns]
```

### Example 2: Architecture Discussion
```
User: "@Architect @DBA @DevOps design a payment system"

Architect: "I propose microservices. @DBA how should we handle transactions?"

DBA: "Use distributed transactions with saga pattern. @DevOps can we deploy this?"

DevOps: "Yes, but we need service mesh. @Architect does that fit your design?"

Architect: "Perfect! Let me update... @SecurityExpert security concerns?"

SecurityExpert: "PCI compliance requires... @Architect @DBA this impacts your design..."

[conversation continues with all participants]
```

### Example 3: Hitting Turn Limit
```
[After 25 turns of agent discussion]

⏸️ Conversation Paused (25 turns)
The agents have been conversing for 25 turns. @Architect, @DBA want to continue.

User clicks [Continue]

[Another 25 turns allowed, conversation resumes]

Architect: "Following up on the caching strategy..."
DBA: "Right, as I mentioned earlier..."
```

## Configuration

### Turn Limit
Currently set to **25 turns** per approval cycle.

Can be modified in:
```python
# backend/app/services/team_chat_service.py
max_turns = 25  # Change this value
```

### Tool Support
Enable tools per agent in agent config:
```python
{
  "enable_tools": true
}
```

## Benefits

1. **Autonomous Collaboration** - Agents work together without constant user input
2. **Deep Discussions** - Complex topics get thorough exploration
3. **Tool Integration** - Agents can take action during discussions
4. **User Control** - Turn limits prevent runaway conversations
5. **Natural Flow** - Mimics real team discussions

## Troubleshooting

**Agents not continuing conversation:**
- Check if @mentions are being used
- Verify agents are in the same team chat
- Look for typos in agent names

**Hitting turn limit too quickly:**
- Agents may be too chatty
- Consider clearer initial prompt
- Adjust turn limit if needed

**Agents going in circles:**
- Click "Stop Here" at approval prompt
- Send new message to redirect
- Review agent system prompts

## Future Enhancements

- Configurable turn limits per team
- Conversation summaries at checkpoints
- Auto-stop when conclusion reached
- Parallel agent discussions
- Conversation branching

