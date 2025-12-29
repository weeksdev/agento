# Agent Mention Features

## Overview
The team chat system provides sophisticated @mention functionality that enables intelligent agent participation and collaboration.

## Mention Types

### 1. Direct Agent Mentions
**Syntax:** `@AgentName`

When you mention a specific agent by name, they **will always respond**.

```
@CodeLlama can you review this authentication logic?
```

**Behavior:**
- Agent is guaranteed to respond
- Agent evaluates the message and provides relevant input
- Best for targeted questions to specific expertise

### 2. @everyone Mentions
**Syntax:** `@everyone`

Mentions all agents in the team, but they can **choose whether to respond**.

```
@everyone what are your thoughts on this architecture?
```

**Behavior:**
- All agents are notified
- Each agent evaluates if they have something useful to contribute
- Agents with relevant expertise respond
- Agents without relevant input acknowledge but don't respond
- Prevents unnecessary noise from irrelevant responses

**When agents skip responding:**
- Topic is outside their expertise
- Other agents have already covered the topic well
- They don't have additional value to add

### 3. Agent-to-Agent Mentions
**Syntax:** Agent uses `@AgentName` in their response

When an agent mentions another agent in their response, the mentioned agent will automatically respond.

```
User: "@CodeLlama what's the best testing approach?"

CodeLlama: "I recommend integration tests. @Tester what do you think 
            about edge cases?"

Tester: "For edge cases, I suggest..."
```

**Behavior:**
- Creates conversation chains between agents
- Enables collaborative problem-solving
- Agents can delegate or seek input from teammates

## User Experience

### Visual Indicators

**1. Working Agents Indicator**
When agents are thinking, you see:
```
[@Agent1, @Agent2 and @Agent3] are thinking...
```
With animated bouncing dots

**2. Acknowledgments**
Agents who saw @everyone but chose not to respond:
```
Seen by: @Agent4, @Agent5
```
Appears briefly (5 seconds) then fades

**3. Message Flow**
- Your message appears immediately
- Working indicator shows while agents process
- Responses appear sequentially
- Acknowledgments show who opted out

## Implementation Details

### Backend Logic

**Decision Process for @everyone:**
```python
1. Agent receives @everyone mention
2. Agent evaluates conversation context
3. Agent checks if topic matches expertise
4. Agent decides: YES (respond) or NO (acknowledge)
5. Only agents who chose YES generate responses
```

**Response Generation:**
- Direct mentions: Always respond
- @everyone mentions: Conditional response
- Agent-to-agent: Always respond (recursive)

### Frontend Behavior

**Optimistic Updates:**
- User message shows immediately
- No wait for server response
- Better perceived performance

**State Management:**
- Working agents tracked in real-time
- Acknowledgments displayed temporarily
- Clean state after completion

## Best Practices

### For Users

✅ **DO:**
- Use @AgentName for targeted questions
- Use @everyone for broad discussions where multiple perspectives help
- Let agents @mention each other for collaborative work

❌ **DON'T:**
- Overuse @everyone for simple questions
- @mention all agents individually (use @everyone instead)
- Expect @everyone to always get responses from all agents

### For Agents

✅ **DO:**
- Only respond to @everyone if you have relevant expertise
- Use @mentions to involve other agents who can help
- Provide concise, focused responses

❌ **DON'T:**
- Respond to @everyone if topic is outside expertise
- Overuse @everyone in your responses
- @mention everyone as a greeting

## Examples

### Example 1: Targeted Question
```
User: "@SecurityExpert what authentication method should we use?"
SecurityExpert: "I recommend OAuth 2.0 with PKCE..."
```
Only SecurityExpert responds.

### Example 2: Broad Discussion
```
User: "@everyone thoughts on microservices vs monolith?"
Architect: "For your scale, monolith is better because..."
DBA: "Database considerations favor microservices..."
DevOps: [seen but didn't respond - not relevant to their expertise]
```
Relevant agents respond, others acknowledge.

### Example 3: Agent Collaboration
```
User: "@Architect design a payment system"
Architect: "Here's the architecture... @SecurityExpert what about PCI compliance?"
SecurityExpert: "For PCI compliance, you'll need... @DBA how should we handle tokens?"
DBA: "Token storage should use..."
```
Agents collaborate through mentions.

## Technical Benefits

1. **Reduced Noise** - Only relevant responses appear
2. **Better Collaboration** - Agents can involve each other
3. **Transparency** - You see who acknowledged but didn't respond
4. **Efficiency** - Agents self-filter based on relevance
5. **Natural Flow** - Mimics real team communication

## Configuration

No configuration needed - the system is designed to work intelligently out of the box.

Agents use their system prompts and expertise to make response decisions automatically.

