# Agent Quick Reference Card

Quick cheat sheet for using predesigned agents in team chats.

## 🚀 Quick Start

```bash
# Create all predesigned agents
cd scripts
python create_dev_team_agents.py
```

---

## 📋 Development Team

### Perfect for: Software development projects

| Agent | Role | Has Tools? | Main Purpose |
|-------|------|-----------|--------------|
| 🏗️ **Planner** | Architect | ✅ Memory, Data, Time | Creates plans & breaks down tasks |
| 💻 **Code_Monkey** | Engineer | ✅ Files, Data, Memory, Web | Writes actual code |
| 🧪 **Tester** | QA | ✅ Files, System, Data, Memory, Web | Tests & finds bugs |
| 🎭 **Comedian** | Morale | ❌ Pure chat | Keeps spirits high |

### Typical Workflow

```
1. 👤 User: "Build authentication system"
2. 🏗️ Planner: Analyzes → Creates architecture → Assigns tasks
3. 💻 Code_Monkey: Implements code → Creates files
4. 🧪 Tester: Reviews code → Runs tests → Reports issues
5. 🎭 Comedian: Keeps everyone motivated!
```

---

## 📚 Alternative Personas

### Perfect for: General discussion, learning, brainstorming

| Agent | Role | Has Tools? | Main Purpose |
|-------|------|-----------|--------------|
| 🎓 **Professor** | Expert | ✅ Memory, Data, Web | Deep analysis & education |
| 🎉 **Buddy** | Cheerleader | ❌ Pure chat | Encouragement & positivity |

---

## 🎯 Usage Recommendations

### Software Development
```
Team: Planner + Code_Monkey + Tester (+ Comedian)
Use when: Building features, fixing bugs, refactoring
```

### Learning / Discussion
```
Team: Professor + Buddy
Use when: Asking questions, exploring topics
```

### Brainstorming
```
Team: Planner + Professor + Buddy + Comedian
Use when: Generating ideas, exploring options
```

### Code Review
```
Team: Tester + Code_Monkey
Use when: Reviewing existing code
```

---

## 🛠️ Tool Access at a Glance

| Tool Category | What it does | Who has it |
|--------------|--------------|------------|
| **Filesystem** | Read/write files | Code_Monkey, Tester |
| **System** | Run commands | Tester* |
| **Memory** | Remember context | Planner, Code_Monkey, Tester, Professor |
| **Data** | Parse/analyze data | Planner, Code_Monkey, Tester, Professor |
| **Time** | Dates & schedules | Planner |
| **Web** | HTTP requests | Code_Monkey, Tester, Professor |

*Requires approval

---

## 💬 Communication Styles

### Planner
```
✅ "Let me break this down..."
✅ Uses bullet points and structure
✅ Focuses on strategy
❌ Doesn't write code
```

### Code_Monkey
```
✅ "I'll implement..."
✅ Shows code examples
✅ Reports file changes
❌ Doesn't do planning
```

### Tester
```
✅ "Testing results: ✅ PASS / ❌ FAIL"
✅ Lists issues with severity
✅ Suggests specific fixes
❌ Doesn't write features (only tests)
```

### Comedian
```
✅ Uses humor & emojis
✅ Keeps it light (2-3 sentences)
✅ Celebrates progress
❌ Never gives technical advice
```

### Professor
```
✅ "Let me analyze this..."
✅ Detailed explanations
✅ References best practices
```

### Buddy
```
✅ "Great question! 🎉"
✅ Always positive & brief
✅ Lots of emojis
```

---

## 🔒 Safety Features

### Automatic Approvals Required For:
- ⚠️ Deleting files
- ⚠️ Running system commands
- ⚠️ Writing to sensitive locations

### Who Can Do What:

| Action | Planner | Code_Monkey | Tester | Others |
|--------|---------|-------------|--------|--------|
| Plan & strategize | ✅ | ❌ | ❌ | ❌ |
| Write code files | ❌ | ✅ | ❌ | ❌ |
| Delete files | ❌ | ⚠️ Needs approval | ⚠️ Needs approval | ❌ |
| Run commands | ❌ | ⚠️ Needs approval | ⚠️ Needs approval | ❌ |
| Read files | ❌ | ✅ | ✅ | ❌ |
| Store memories | ✅ | ✅ | ✅ | ✅ (if enabled) |

---

## 📖 Example Conversations

### Example 1: Building a Feature

```
User: "Add a login page to our app"

Planner: "Let me break this down:
  Requirements:
  - Login form with email/password
  - Error handling
  - Session management
  
  Implementation Plan:
  1. [Code_Monkey] Create login component
  2. [Code_Monkey] Add validation
  3. [Code_Monkey] Integrate with auth API
  4. [Tester] Test all scenarios"

Code_Monkey: "Starting implementation:
  Creating:
  - components/LoginForm.tsx
  - hooks/useAuth.ts
  - api/auth.ts
  
  Status: Writing LoginForm component now..."

Tester: "I'll prepare test cases:
  - Valid credentials
  - Invalid credentials
  - Empty fields
  - Network errors
  
  Will test once Code_Monkey completes."

Comedian: "Team Login is assembling! 🦸‍♂️ 
  Planner's got the blueprints, Code_Monkey's 
  building, and Tester's got the checklist! 🎯"
```

### Example 2: Code Review

```
User: "Review this authentication code"

Tester: "Reviewing authentication code...
  
  Test Results:
  ✅ PASS: Password hashing implemented
  ❌ FAIL: No rate limiting
  ⚠️  WARNING: Weak password validation
  
  Issues:
  1. [HIGH] Missing rate limiting
     Fix: Add rate limiter middleware
  2. [MEDIUM] Accepts weak passwords
     Fix: Enforce min 8 chars + special chars"

Code_Monkey: "I can fix these issues:
  1. Adding rate-limiter-flexible package
  2. Updating password validation regex
  
  Will implement now..."
```

### Example 3: Learning Discussion

```
User: "How do websockets work?"

Professor: "Let me explain websockets methodically.
  
  WebSockets are a protocol for bidirectional 
  communication:
  
  1. Connection Phase:
     - Client sends HTTP upgrade request
     - Server accepts and switches protocols
  
  2. Communication Phase:
     - Full-duplex communication
     - Both sides can send messages
  
  3. Key Advantages:
     - Low latency (no polling)
     - Efficient (persistent connection)
     - Real-time updates
  
  Common use cases: chat apps, live updates, 
  collaborative editing..."

Buddy: "Awesome question! 🎉 WebSockets are 
  super cool for real-time stuff! Professor 
  explained it perfectly! You're learning 
  great things! ✨"
```

---

## 🎨 Customization Tips

### Change Model
Edit `scripts/create_dev_team_agents.py`:
```python
"model": "ollama/llama3",  # or "gpt-4", "claude-3", etc.
```

### Add More Tools
```python
"enabled_toolsets": [
    "memory_tools",
    "your_custom_tools"  # Add here
],
```

### Adjust Personality
Edit the `system_prompt` field to change behavior.

---

## 🐛 Troubleshooting

### Agent not using tools?
- Check `enabled_toolsets` in config
- Verify agent knows tools are available

### Getting approval prompts?
- Normal for delete/execute operations
- Adjust `requires_approval` list to change

### Agent not following persona?
- System prompt might need refinement
- Model might need better instructions
- Try lowering temperature parameter

---

## 📚 More Information

- **Full Documentation**: `PREDESIGNED_AGENTS.md`
- **Tool Details**: `documentation/TOOLSET_USAGE_GUIDE.md`
- **Team Chat Guide**: `TEAM_CHAT_QUICKSTART.md`
- **Creating Custom Agents**: `AGENT_CREATOR_GUIDE.md`

---

## 🎯 Pro Tips

1. **Start with Planner** - Let them create the strategy first
2. **One task at a time** - Don't overwhelm with multiple requests
3. **Review before proceeding** - Check Planner's plan before implementation
4. **Use Tester liberally** - QA catches issues early
5. **Keep Comedian around** - Makes long sessions fun!
6. **Trust the roles** - Don't ask Comedian for code advice
7. **Iterate** - Fix issues Tester finds, repeat
8. **Save context** - Agents with memory_tools remember important info

---

## 🚦 When to Use Which Team

| Your Goal | Recommended Team | Why |
|-----------|-----------------|-----|
| Build new feature | Planner + Code_Monkey + Tester | Full development cycle |
| Fix bug | Code_Monkey + Tester | Implementation + validation |
| Learn concept | Professor + Buddy | Education + encouragement |
| Brainstorm ideas | Planner + Professor | Strategy + expertise |
| Code review | Tester + Code_Monkey | Review + fixes |
| Planning only | Planner | Just need the strategy |
| Quick question | Professor or Buddy | Depends on complexity |

---

**Happy coding with your AI team! 🚀**

