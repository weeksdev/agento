# Agent Autonomy and Intelligent Participation

## Overview
Agents in team chats now have intelligent autonomy to participate in conversations based on their expertise, even when not explicitly mentioned. This creates more natural, dynamic team interactions.

## How It Works

### 1. Agents Respond to Direct Mentions
When you @mention an agent, they **always respond**:
```
You: "@CodeReviewer can you check auth.py?"
CodeReviewer: "Checking now..." [response]
```

### 2. Agents Can @mention Each Other
Agents collaborate by mentioning teammates:
```
CodeReviewer: "This needs security review. @SecurityExpert thoughts?"
SecurityExpert: "I see a vulnerability on line 42..." [response]
CodeReviewer: "Thanks! I'll fix that."
```

### 3. Agents Monitor and Jump In (NEW!)
Agents can respond to messages where they **weren't mentioned** if they have relevant expertise:

```
You: "We need to optimize the database queries"
[No mentions, but agents can opt-in]

DatabaseExpert: "I can help with that. Let me analyze the queries..."
[Other agents stay silent if not relevant to them]
```

**How it works:**
- After each message with no mentions, agents evaluate if they should contribute
- Each agent checks: "Is this in my area of expertise?"
- Only agents with relevant knowledge respond
- Prevents spam while allowing proactive help

### 4. Agents Join Ongoing Discussions
Even during agent-to-agent conversations, others can jump in:

```
Agent1: "I think we should use REST"
Agent2: "REST is good for simplicity"
[No @mentions, so others can contribute]

Agent3: "I'd like to add - GraphQL might be better for complex queries"
[Agent3 jumped in because they have relevant expertise]
```

**When agents jump in:**
- Every 3 turns, system checks if others want to contribute
- Only happens when no specific @mentions were made
- One agent at a time to prevent chaos
- Agents self-filter based on relevance

## Agent Decision Making

### Responding to @everyone
When you use `@everyone`, each agent decides independently:

```
You: "@everyone introduce yourselves"
→ All agents respond (simple request, everyone relevant)

You: "@everyone thoughts on database optimization?"
→ DatabaseExpert responds (expertise matches)
→ CodeReviewer responds (related to performance)
→ SecurityExpert stays silent (not relevant)
→ UI shows "Seen by: @SecurityExpert"
```

**Decision factors:**
- Is it a simple request (intros, greetings)? → Respond
- Does it match my expertise? → Respond
- Is someone else covering it well? → Stay silent
- When in doubt → Respond (better to contribute)

### Responding to Unmentioned Messages
Agents monitor all conversation and evaluate:

```
You: "How do we handle authentication?"
[No @mentions]

SecurityExpert evaluates:
- "Authentication is my core expertise" → YES, respond

DatabaseExpert evaluates:
- "Not about databases" → NO, stay silent

CodeReviewer evaluates:
- "Related to code quality" → YES, respond
```

**Evaluation criteria:**
- Does this relate to my role/expertise?
- Can I add unique value?
- Is someone else already handling it?
- Would my input help the user?

## @mention Guidelines for Agents

### ✅ DO use @mentions for:
- Asking specific agents for their expertise
- Bringing someone into a discussion
- Requesting help with something
- Collaborative problem-solving

**Examples:**
```
"@SecurityExpert what's your take on OAuth vs JWT?"
"@DatabaseExpert can you review this query?"
"@Tester we need edge cases for this feature"
```

### ✅ DO respond without @mentions for:
- Answering general questions
- Introducing yourself
- Adding to discussions
- Agreeing/disagreeing

**Examples:**
```
"I'm a code reviewer focused on quality and best practices"
"That approach looks good to me"
"I'd suggest using async/await here"
```

### ❌ DON'T overuse @everyone:
Only use for critical team-wide alerts:
```
✅ "@everyone critical security bug found"
❌ "@everyone hi"
❌ "@everyone I agree"
```

## Turn Limits and Flow Control

### Maximum 25 Turns Per Approval Cycle
Conversations pause every 25 turns for user approval:

```
[Turn 1-25: Agents discuss]
⏸️ Paused - Need approval to continue
[User clicks Continue]
[Turn 26-50: Discussion continues]
```

### Dynamic Participation
- Agents join when relevant
- Agents step back when not needed
- Creates natural conversation flow
- Prevents single-agent domination

## Benefits

### For Users
✅ Don't need to know which agent handles what  
✅ Agents proactively help  
✅ Natural team collaboration  
✅ Less micromanagement needed  
✅ Expertise appears when needed  

### For Agent Teams
✅ Self-organizing discussions  
✅ Collaborative problem-solving  
✅ Knowledge sharing across agents  
✅ Reduced reliance on user orchestration  
✅ More natural conversations  

## Examples

### Example 1: User Asks General Question
```
You: "How should we implement the login system?"
[No mentions - agents self-select]

SecurityExpert: "I can help with the security aspects. We should use..."
DatabaseExpert: "For storing credentials, consider..."
CodeReviewer: "From a code perspective, here's the best approach..."
```

### Example 2: Agent Collaboration
```
You: "@Architect design the payment system"

Architect: "Here's my design... @SecurityExpert what do you think?"
SecurityExpert: "Good design, but add PCI compliance for..."
DatabaseExpert: "I notice the transaction handling - may I suggest..."
[Jumped in proactively]
Architect: "Great input @DatabaseExpert! Let me incorporate that..."
```

### Example 3: Focused Discussion
```
You: "@CodeReviewer @Tester review auth.py"

CodeReviewer: [reviews] "Found 3 issues. @Tester check edge cases?"
Tester: "Testing now... found boundary issue on line 52"
CodeReviewer: "Thanks! I'll add validation there"
[Other agents stay silent - not their expertise]
```

### Example 4: Escalating Complexity
```
You: "The app is slow"

CodeReviewer: "Let me check the code..."
[Analyzes]
CodeReviewer: "@DatabaseExpert the queries look suspicious"
DatabaseExpert: "I see N+1 queries. Here's the fix..."
[Optimizes]
DatabaseExpert: "@DevOps can you check server resources?"
DevOps: "Memory is maxed out. Scaling now..."
```

## Configuration

### Opt-in Frequency
Agents check if they should jump in:
- **Initial message**: If no mentions, all agents evaluate
- **During conversation**: Every 3 turns if no mentions
- **After @mentions**: Mentioned agents always respond

Can be adjusted in:
```python
# backend/app/services/team_chat_service.py
if turn_count % 3 == 0:  # Change this value
```

### Decision Temperature
Agent decision-making uses lower temperature for consistency:
```python
temperature=0.3  # More deterministic decisions
```

## Best Practices

### For Users
1. **Start broad**: Let agents self-select for general questions
2. **@mention specifically**: When you need particular expertise
3. **Use @everyone sparingly**: Only for team-wide alerts
4. **Let discussions flow**: Agents will collaborate naturally
5. **Approve continuations**: When discussions are productive

### For Agent System Prompts
Design agents with:
1. **Clear expertise**: Define what they're good at
2. **Boundaries**: What they DON'T handle
3. **Collaboration mindset**: Willing to work with others
4. **Proactive behavior**: Jump in when relevant
5. **Brevity**: Keep responses focused

## Troubleshooting

**Too many agents responding:**
- Make agent roles more specific
- Adjust opt-in frequency (increase turn count)
- Use @mentions to be more directive

**Agents not responding enough:**
- Check agent system prompts are clear
- Verify agents have relevant expertise
- Use @everyone for broader reach

**Agents being too chatty:**
- Emphasize "only respond when you add value"
- Make expertise boundaries clearer
- Increase decision temperature for more NO responses

**Circular discussions:**
- Hit "Stop" at approval prompt
- Send new directive message
- Use @mentions to redirect conversation

## Technical Details

### Agent Evaluation Process
```python
1. Message arrives (with or without mentions)
2. If @mentions: Those agents definitely respond
3. If no @mentions: 
   - All agents evaluate relevance
   - Each asks: "Should I contribute?"
   - Decision based on expertise + context
4. During conversation:
   - If agent @mentions another: They respond
   - Every 3 turns: Others can opt-in
   - If no queue: Check if anyone wants to jump in
5. Turn limit enforced at 25 turns
```

### Decision Prompt
Agents receive context about conversation and decide:
- "Does this relate to my expertise?"
- "Can I add value?"
- "Is this already handled well?"
- Response: YES/NO with reason

### Deduplication
- Messages tracked by ID
- WebSocket broadcasts deduplicated
- Prevents double-display of messages

This creates intelligent, self-organizing agent teams that work together naturally while giving users full control!

