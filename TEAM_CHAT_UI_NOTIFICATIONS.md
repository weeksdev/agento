# Team Chat UI Notifications

## Overview
The team chat UI provides comprehensive real-time feedback about agent activity, decisions, and conversation flow through subtle, non-intrusive notifications.

## Notification Types

### 1. 🟦 **Active Agent Indicator** (Primary)
**When shown:** When an agent is actively generating a response  
**Location:** Main chat area, above messages  
**Style:** Blue background with animated bouncing dots  

```
[●●●] @AgentName is working on a response...
```

**Details:**
- Large, prominent indicator
- Shows which specific agent is working
- Animated dots provide activity feedback
- Appears immediately when agent starts working
- Disappears when agent finishes

**Visual:**
- Blue border and background (`bg-primary-50 border-primary-200`)
- Agent name in bold
- Pulsing animation dots

---

### 2. 🟢 **Agent Opt-In Notification** (Subtle)
**When shown:** Agent decides to join conversation (wasn't mentioned)  
**Location:** Center of chat, inline with messages  
**Style:** Small emerald pill badge  

```
● @AgentName is joining the conversation
```

**Details:**
- Shows when agents proactively contribute
- Indicates autonomous agent behavior
- Fades out after 10 seconds
- Small and unobtrusive

**Visual:**
- Emerald green dot and border
- Rounded pill shape
- Italic text
- Fade-in animation

---

### 3. ⚪ **Agent Opt-Out Notification** (Subtle)
**When shown:** Agent decides NOT to respond  
**Location:** Center of chat, inline with messages  
**Style:** Small gray pill badge  

```
○ @AgentName opted not to respond
```

**Details:**
- Shows agents evaluated but declined to respond
- Confirms agents are monitoring conversation
- Prevents "dead air" confusion
- Fades out after 10 seconds
- Very subtle to avoid clutter

**Visual:**
- Gray dot and border
- Rounded pill shape
- Italic text
- Fade-in animation

---

### 4. ⏸️ **Conversation Pause Modal** (Critical)
**When shown:** After 25 turns of agent conversation  
**Location:** Center of chat, prominent modal  
**Style:** Amber alert box with action buttons  

```
⏸️ Conversation Paused (25 turns)

The agents have been conversing for 25 turns.
@Agent1, @Agent2 want to continue.

[Continue (25 more turns)]  [Stop Here]
```

**Details:**
- Requires user action
- Shows turn count
- Lists agents waiting to continue
- Two clear action buttons
- Prevents runaway conversations

**Visual:**
- Amber/yellow alert color
- Large pause emoji
- Bold heading
- Prominent buttons

---

### 5. 💬 **Standard Message Display**
**User messages:** Right-aligned, blue background  
**Agent messages:** Left-aligned, white background with border  

Each agent message shows:
- Agent avatar (colored circle with initial)
- Agent name and model
- Message content
- Timestamp

---

## Notification Flow Examples

### Example 1: User Sends @everyone
```
1. User: "@everyone introduce yourselves"
   [Your message appears immediately]

2. [●●●] @Agent1 is working on a response...
   [Active indicator for Agent1]

3. Agent1: "Hi! I'm Agent1, focused on..."
   [Agent1's message appears]

4. ○ @Agent2 opted not to respond
   [Small gray notification]

5. [●●●] @Agent3 is working on a response...
   [Active indicator switches to Agent3]

6. Agent3: "Hello! I'm Agent3, specialized in..."
   [Agent3's message appears]
```

### Example 2: Agent-to-Agent Conversation
```
1. User: "@Agent1 analyze this code"
   [Your message]

2. [●●●] @Agent1 is working on a response...
   [Active indicator]

3. Agent1: "Found issues. @Agent2 can you test this?"
   [Agent1's message with @mention]

4. [●●●] @Agent2 is working on a response...
   [Indicator switches to Agent2]

5. Agent2: "Testing now... found edge case"
   [Agent2's message]

6. [●●●] @Agent1 is working on a response...
   [Back to Agent1]

7. Agent1: "Thanks! Fixed the edge case"
   [Final message]
```

### Example 3: Agent Opts-In During Discussion
```
1. Agent1: "We should use REST APIs"
   [Agent discussing]

2. Agent2: "REST is simple and reliable"
   [Another agent agrees]

3. ● @Agent3 is joining the conversation
   [Small emerald notification]

4. [●●●] @Agent3 is working on a response...
   [Active indicator]

5. Agent3: "I'd add - GraphQL works better for complex queries"
   [Agent3 contributed without being mentioned]
```

### Example 4: Hitting Turn Limit
```
[After 24 turns of back-and-forth]

25. Agent2: "@Agent1 what about caching?"
    [Turn 25 reached]

⏸️ Conversation Paused (25 turns)
The agents have been conversing for 25 turns.
@Agent1, @Agent2 want to continue.

[User clicks "Continue"]

26. [●●●] @Agent1 is working on a response...
    [Conversation resumes]
```

---

## Visual Hierarchy

### **Most Prominent → Least Prominent**

1. **🟦 Active Agent Indicator** (Large, blue, animated)
   - Main focus - shows current activity
   - Unmissable during conversations

2. **⏸️ Pause Modal** (Large, amber, blocking)
   - Requires user decision
   - Only appears every 25 turns

3. **💬 Agent Messages** (Standard size, white/blue)
   - Primary content
   - Normal conversation flow

4. **🟢 Opt-In Notification** (Small, emerald, subtle)
   - Informative but non-critical
   - Quick fade-in animation

5. **⚪ Opt-Out Notification** (Smallest, gray, very subtle)
   - Background information
   - Least visually prominent
   - Shows agents are monitoring

---

## Design Principles

### ✅ **DO:**
- **Progressive Enhancement**: More important notifications are more prominent
- **Temporary Notifications**: Opt-in/opt-out fade after 10 seconds
- **Smooth Animations**: Fade-in for appearing, no jarring changes
- **Clear Status**: Always know if agents are working or idle
- **Unambiguous Actions**: Clear buttons for user decisions

### ❌ **DON'T:**
- Overwhelm with too many persistent notifications
- Use bright colors for non-critical info
- Block conversation view with notifications
- Keep notifications visible indefinitely
- Use confusing or ambiguous language

---

## Color Coding

| Color | Meaning | Usage |
|-------|---------|-------|
| 🟦 **Blue** (Primary) | Active work | Agent currently responding |
| 🟢 **Emerald** | Positive action | Agent joining conversation |
| ⚪ **Gray** | Passive/Neutral | Agent declining to respond |
| 🟡 **Amber** | Warning/Pause | Conversation hit limit |
| 🔵 **Blue** | User | User messages |
| ⚪ **White** | Agent | Agent messages |

---

## Accessibility Features

### Screen Reader Support
- Active indicator announces: "Agent [Name] is working on a response"
- Opt-in announces: "Agent [Name] has joined the conversation"
- Opt-out announces: "Agent [Name] declined to respond"
- Modal announces: "Conversation paused at 25 turns"

### Visual Indicators
- Color + Icon + Text (not color alone)
- High contrast text
- Clear hover states on buttons
- Consistent positioning

### Keyboard Navigation
- Modal buttons are keyboard accessible
- Enter to approve, Escape to deny
- Tab navigation through UI

---

## Technical Implementation

### WebSocket Events
```typescript
'agent_working' → Show active indicator
'agent_opt_in' → Show opt-in notification
'agent_opt_out' → Show opt-out notification
'message' → Display message
```

### Notification Lifecycle
```
1. WebSocket event received
2. Notification added to state
3. Fade-in animation plays
4. Timer starts (10 seconds)
5. Notification removed from state
6. Fade-out (implicit via removal)
```

### State Management
- `workingAgents`: Current active agent(s)
- `systemNotifications`: Array of opt-in/opt-out notifications
- `needsApproval`: Boolean for pause modal
- `turnCount`: Number of conversation turns

---

## User Benefits

✅ **Always know what's happening**: Clear feedback about agent status  
✅ **No confusion about silence**: Opt-out shows agents are monitoring  
✅ **Smooth experience**: Subtle animations, no jarring changes  
✅ **Control over long conversations**: Approval required every 25 turns  
✅ **Understand agent autonomy**: See when agents join proactively  
✅ **Non-overwhelming**: Small, temporary notifications for non-critical info  

---

## Configuration

### Notification Duration
```typescript
// Auto-clear after 10 seconds
setTimeout(() => clearNotification(), 10000);
```

### Turn Limit
```python
# backend/app/services/team_chat_service.py
max_turns = 25  # Adjust as needed
```

### Animation Speed
```css
/* frontend/src/index.css */
.animate-fade-in {
  animation: fadeIn 0.3s ease-out;
}
```

---

## Troubleshooting

**Not seeing active indicator:**
- Check WebSocket connection
- Verify `agent_working` events are being sent
- Check browser console for errors

**Notifications not disappearing:**
- Verify auto-clear timer is running
- Check for memory leaks in useEffect
- Ensure onClearNotification is called

**Too many opt-out notifications:**
- Adjust agent decision prompts
- Make agent expertise more specific
- Reduce frequency of opt-in checks

**Modal not appearing:**
- Verify turn count tracking
- Check needs_approval state
- Ensure modal isn't being blocked by other UI

This comprehensive notification system keeps users informed without overwhelming them, creating a transparent and intuitive multi-agent conversation experience!

