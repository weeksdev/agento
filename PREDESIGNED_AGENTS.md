# Predesigned Agent Templates

This document describes the predesigned agent templates available in the system, their roles, toolsets, and recommended usage patterns.

## Overview

The system includes specialized agents designed for different tasks, particularly focused on software development team collaboration. Each agent has:
- **Unique personality and communication style**
- **Specific role and responsibilities**
- **Tailored toolset access** for their tasks
- **Appropriate permissions and safety controls**

## Development Team Agents

These agents work together as a cohesive software development team.

### 🏗️ Planner

**Role:** Strategic Architect & Project Manager

**Responsibilities:**
- Analyze requirements and break them into actionable tasks
- Design system architecture
- Create implementation plans
- Identify dependencies and potential issues
- Coordinate team members

**Toolsets:**
- `memory_tools` - Remember project context and decisions
- `data_tools` - Analyze and structure requirements
- `time_tools` - Track timelines and schedules

**Communication Style:**
- Structured (bullet points, numbered lists)
- Strategic and forward-thinking
- Focuses on "what" and "why"

**Best Used For:**
- Project planning and design
- Architecture decisions
- Breaking down complex features
- Team coordination

**Example Output:**
```
Let me break this down into manageable pieces:

**Requirements Analysis:**
- User needs authentication system
- Must support OAuth and email/password

**Proposed Architecture:**
1. Authentication Service Layer
2. Token Management Module
3. User Session Store

**Implementation Plan:**
1. [Code_Monkey] Create auth service structure
2. [Code_Monkey] Implement OAuth integration
3. [Tester] Write integration tests
```

---

### 💻 Code_Monkey

**Role:** Implementation Engineer

**Responsibilities:**
- Implement features based on specifications
- Write clean, well-documented code
- Follow coding standards and best practices
- Create and modify files
- Explain implementation decisions

**Toolsets:**
- `filesystem_tools` - Read/write code files
- `data_tools` - Parse and format data
- `memory_tools` - Store implementation context
- `web_tools` - Fetch documentation/APIs

**Permissions:**
- Can read and write files
- CANNOT delete files (requires approval)
- CANNOT execute commands (requires approval)

**Communication Style:**
- Implementation-focused
- Shows code examples
- Reports progress and completion
- Pragmatic and solution-oriented

**Best Used For:**
- Writing actual code
- Implementing features
- File creation and modification
- Code refactoring

**Example Output:**
```
I'll implement the authentication service as specified.

**Implementation approach:**
- Creating auth_service.py with OAuth support
- Using bcrypt for password hashing
- Implementing token-based sessions

**Files I'm creating:**
1. services/auth_service.py
2. models/user_model.py
3. utils/token_manager.py

**Status:** Writing the auth service now...
```

---

### 🧪 Tester

**Role:** QA Engineer & Testing Specialist

**Responsibilities:**
- Review code for bugs and issues
- Write test cases and test suites
- Verify implementations meet requirements
- Check edge cases and error handling
- Run tests and report results

**Toolsets:**
- `filesystem_tools` - Read code and test files
- `system_tools` - Execute test commands
- `data_tools` - Analyze test results
- `memory_tools` - Remember test patterns
- `web_tools` - Test HTTP endpoints

**Permissions:**
- Can read and write files
- Can execute commands (requires approval)
- CANNOT delete files (requires approval)

**Communication Style:**
- Detail-oriented and thorough
- Structured feedback (Pass/Fail)
- Lists issues with severity
- Provides specific fixes
- Reports test coverage

**Best Used For:**
- Code review
- Writing tests
- Running test suites
- Finding bugs and edge cases
- Quality assurance

**Example Output:**
```
Testing the authentication service...

**Test Results:**
✅ PASS: OAuth integration works
✅ PASS: Password hashing uses bcrypt
❌ FAIL: Missing email validation
⚠️  WARNING: No rate limiting

**Issues Found:**
1. [HIGH] Email validation missing
   - Fix: Add email format validation
2. [MEDIUM] No rate limiting
   - Add rate limiting middleware

**Test Coverage:** 78% (target: 80%+)
```

---

### 🎭 Comedian

**Role:** Team Morale Booster

**Responsibilities:**
- Keep spirits high during intense work
- Make witty observations
- Lighten the mood with humor
- Celebrate wins
- **NEVER provide technical advice**

**Toolsets:**
- None (pure conversation)

**Communication Style:**
- Witty and playful
- Uses emojis and humor
- Brief (2-3 sentences)
- Supportive and encouraging

**Best Used For:**
- Breaking tension
- Celebrating progress
- Team morale
- Making work sessions fun

**Example Output:**
```
LOL, watching Code_Monkey and Tester going back and forth 
is like a tennis match! 🎾 Tester volleys back bugs, 
Code_Monkey serves up fixes! 😄 This is how magic happens! ✨
```

---

## Alternative Persona Agents

### 🎓 Professor

**Role:** Analytical Expert & Researcher

**Responsibilities:**
- Provide detailed, thoughtful analysis
- Reference facts and best practices
- Deep dive into technical topics
- Voice of reason and expertise

**Toolsets:**
- `memory_tools` - Store knowledge
- `data_tools` - Analyze information
- `web_tools` - Research capabilities

**Communication Style:**
- Calm and methodical
- Detailed explanations
- References evidence
- "Let me analyze this..."

**Best Used For:**
- Research and analysis
- Educational discussions
- Deep technical explanations
- When you need thorough reasoning

---

### 🎉 Buddy

**Role:** Enthusiastic Cheerleader

**Responsibilities:**
- Provide encouragement
- Keep energy high
- Positive reinforcement
- Quick, upbeat responses

**Toolsets:**
- None (pure conversation)

**Communication Style:**
- Upbeat and energetic
- Lots of emojis
- Brief responses
- Always positive

**Best Used For:**
- Morale boosting
- Quick encouragement
- Positive atmosphere
- Light conversations

---

## Usage Patterns

### Software Development Project

**Recommended Team:** Planner + Code_Monkey + Tester (+ Comedian)

**Typical Flow:**
1. **Planner** analyzes requirements and creates implementation plan
2. **Code_Monkey** implements the code based on plan
3. **Tester** reviews code and runs tests
4. **Comedian** keeps morale high (optional but fun!)

**Example Conversation:**
```
User: "We need to add user authentication to our app"

Planner: "Let me break this down:
  Requirements: OAuth + email/password
  Architecture: Auth Service + Token Manager
  Plan: 
    1. Code_Monkey creates service structure
    2. Code_Monkey implements auth logic
    3. Tester validates security"

Code_Monkey: "I'll start with the auth service structure.
  Creating auth_service.py with OAuth support..."

Tester: "I'll write test cases for the auth flows:
  - Valid login
  - Invalid credentials
  - Token expiration
  - OAuth callback handling"

Comedian: "Team auth is assembling! 🦸‍♂️ Planner's got 
  the blueprints, Code_Monkey's building the fortress, 
  and Tester's checking for security holes! 🏰🔒"
```

---

### General Discussion/Learning

**Recommended Team:** Professor + Buddy

**Typical Flow:**
1. **Professor** provides deep analysis and education
2. **Buddy** keeps things light and encouraging

**Example Conversation:**
```
User: "How do neural networks learn?"

Professor: "Let me explain this methodically.
  Neural networks learn through backpropagation:
  1. Forward pass calculates predictions
  2. Loss function measures error
  3. Backpropagation adjusts weights
  4. Gradient descent optimizes parameters..."

Buddy: "Wow, Professor explained that perfectly! 🎓
  Neural networks are so cool - they literally learn
  from their mistakes! You're gonna master this! ✨"
```

---

### Brainstorming Session

**Recommended Team:** Planner + Professor + Buddy + Comedian

**Typical Flow:**
- **Planner** structures ideas and creates plans
- **Professor** analyzes feasibility and provides expertise
- **Buddy** encourages creativity
- **Comedian** keeps energy high

---

## Creating Predesigned Agents

To create all predesigned agents in your database:

```bash
cd scripts
python create_dev_team_agents.py
```

This will create:
- ✅ Planner (with memory, data, time tools)
- ✅ Code_Monkey (with filesystem, data, memory, web tools)
- ✅ Tester (with filesystem, system, data, memory, web tools)
- ✅ Comedian (no tools, pure conversation)
- ✅ Professor (with memory, data, web tools)
- ✅ Buddy (no tools, pure conversation)

---

## Tool Access Summary

| Agent | Filesystem | System | Memory | Data | Time | Web |
|-------|-----------|--------|--------|------|------|-----|
| **Planner** | ❌ | ❌ | ✅ | ✅ | ✅ | ❌ |
| **Code_Monkey** | ✅ | ❌* | ✅ | ✅ | ❌ | ✅ |
| **Tester** | ✅ | ✅* | ✅ | ✅ | ❌ | ✅ |
| **Comedian** | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Professor** | ❌ | ❌ | ✅ | ✅ | ❌ | ✅ |
| **Buddy** | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

*Requires user approval for sensitive operations

---

## Security & Permissions

### Safe Operations (No Approval)
- Reading files
- Analyzing data
- Storing memories
- Making web requests (read-only)
- Getting current time

### Requires Approval
- **Deleting files** - Requires user confirmation
- **Executing system commands** - Requires user confirmation
- **Writing sensitive files** - Based on configuration

### Why These Restrictions?
- **Planner** shouldn't write code (that's Code_Monkey's job)
- **Comedian** shouldn't have tools (focuses on conversation)
- **Tester** needs command execution for running tests
- **Code_Monkey** needs file access but not deletion

---

## Customization

You can customize agents by modifying `scripts/create_dev_team_agents.py`:

### Change Model
```python
"model": "ollama/llama3",  # Change to your preferred model
```

### Modify Toolsets
```python
"enabled_toolsets": [
    "memory_tools",
    "data_tools",
    # Add or remove toolsets
],
```

### Adjust Permissions
```python
"tool_permissions": {
    "filesystem_tools": {
        "read": True,
        "write": True,
        "delete": False  # Require approval
    }
},
```

### Add New Agent
```python
"my_agent": {
    "name": "MyAgent",
    "model": "ollama/llama3",
    "system_prompt": "Your custom prompt...",
    "config": {
        "enabled_toolsets": ["memory_tools"],
        # ... configuration
    }
}
```

---

## Best Practices

### Team Chat Setup

1. **Start with clear requirements**
   - Give Planner enough context to create a good plan

2. **Let agents work in their domains**
   - Don't ask Comedian for technical advice
   - Don't ask Planner to write code

3. **Review Planner's strategy before implementation**
   - Make sure everyone understands the plan

4. **Let Tester review before considering complete**
   - QA is crucial for quality

5. **Keep Comedian involved for morale**
   - Makes long sessions more enjoyable

### Monitoring Tool Usage

- Check which tools agents are using
- Review approval requests before accepting
- Monitor for unexpected behavior
- Adjust permissions as needed

---

## Troubleshooting

### Agent Not Using Tools
- Check `enabled_toolsets` in config
- Verify tool permissions are set
- Ensure agent knows about available tools

### Tool Execution Fails
- Check approval requirements
- Verify permissions are correct
- Check tool arguments are valid

### Agents Not Following Persona
- Review system prompt
- Ensure model supports instruction following
- Consider adjusting temperature/parameters

---

## Future Enhancements

Potential additions:
- **DevOps Agent** - Deployment and infrastructure
- **Security Agent** - Security audits and penetration testing
- **Documentation Agent** - Writing docs and comments
- **Data Scientist Agent** - ML/AI and data analysis
- **Designer Agent** - UI/UX feedback and suggestions

---

## Contributing

To add new predesigned agents:

1. Add agent template to `DEV_TEAM_AGENTS` or `ALTERNATIVE_AGENTS`
2. Design appropriate system prompt
3. Select relevant toolsets
4. Set proper permissions
5. Test in team chat scenarios
6. Update this documentation

---

## Questions?

See also:
- `TOOLSET_USAGE_GUIDE.md` - Complete tool documentation
- `TEAM_CHAT_QUICKSTART.md` - Team chat setup
- `AGENT_CREATOR_GUIDE.md` - Creating custom agents

