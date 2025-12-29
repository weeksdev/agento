# Getting Started with Predesigned Agents

A quick guide to start using your AI development team right now!

---

## ✅ Your Agents Are Ready!

You now have **6 predesigned agents** available:

| Agent | Role | Best For |
|-------|------|----------|
| 🏗️ **Planner** | Strategic Architect | Planning, architecture, breaking down tasks |
| 💻 **Code_Monkey** | Implementation Engineer | Writing code, creating files |
| 🧪 **Tester** | QA Specialist | Testing, code review, finding bugs |
| 🎭 **Comedian** | Morale Booster | Keeping spirits high, comic relief |
| 🎓 **Professor** | Analytical Expert | Research, deep analysis, education |
| 🎉 **Buddy** | Enthusiastic Cheerleader | Encouragement, positivity |

---

## 🚀 Quick Start: Your First Team Chat

### Step 1: Open the Application

```bash
./run.sh    # Starts everything and opens browser
```

Access at: http://localhost:5173

### Step 2: Create a Team Chat

1. Click **"New Team Chat"** button
2. Give it a name: e.g., "Auth System Development"
3. Select agents:
   - ✅ Planner
   - ✅ Code_Monkey
   - ✅ Tester
   - ✅ Comedian (optional, for fun!)
4. Click **"Create"**

### Step 3: Give Them a Task

Type your requirement:
```
"Build a user authentication system with email and password"
```

### Step 4: Watch Them Work!

The agents will automatically collaborate:
1. **Planner** analyzes and creates plan
2. **Code_Monkey** implements the code
3. **Tester** validates and tests
4. **Comedian** keeps morale high

---

## 💡 Example Conversations

### Example 1: Building a Feature

**You:**
```
Build a login page with email/password authentication
```

**Planner:**
```
Let me break this down:

Requirements Analysis:
- Login form with email/password fields
- Form validation
- Authentication API integration
- Error handling
- Session management

Proposed Architecture:
1. LoginForm component (UI)
2. useAuth hook (authentication logic)
3. API service (backend communication)

Implementation Plan:
1. [Code_Monkey] Create LoginForm.tsx
2. [Code_Monkey] Implement useAuth hook
3. [Code_Monkey] Add form validation
4. [Tester] Test all scenarios

Considerations:
- Security: Use HTTPS, secure tokens
- UX: Loading states, error messages
- Validation: Email format, password strength
```

**Code_Monkey:**
```
Starting implementation...

Creating files:
1. components/LoginForm.tsx
2. hooks/useAuth.ts
3. api/auth.ts

[Uses filesystem tools to create files]

Status: Implementation complete!
- Login form with validation
- Auth hook with error handling
- API integration with token storage
```

**Tester:**
```
Testing login implementation...

Test Results:
✅ PASS: Form renders correctly
✅ PASS: Email validation works
✅ PASS: Password validation works
✅ PASS: API integration successful
❌ FAIL: Missing loading state
⚠️  WARNING: No password visibility toggle

Issues:
1. [MEDIUM] Add loading spinner during auth
2. [LOW] Add show/hide password button

Recommendation: Fix loading state before release
```

**Comedian:**
```
Wow, what teamwork! 🎉 Planner mapped it out, 
Code_Monkey built it lightning fast, and Tester 
caught those polish items! This is how you build 
great software! 🚀✨
```

**Code_Monkey:**
```
Fixing Tester's findings...

Updated:
- Added loading state with spinner
- Added password visibility toggle
- Enhanced error messages

Ready for re-test!
```

**Tester:**
```
Re-testing...

✅ ALL TESTS PASSING
✅ Loading state works perfectly
✅ Password toggle functional
✅ Great UX!

✨ APPROVED FOR PRODUCTION ✨
```

---

### Example 2: Fixing a Bug

**You:**
```
Login button isn't working - nothing happens when clicked
```

**Tester:**
```
Investigating login button issue...

[Reads LoginForm.tsx]

Found the problem!
- Line 42: Missing onClick handler
- Button is not connected to submit function

Severity: HIGH (blocks login functionality)
Fix: Add onClick={handleSubmit} to button
```

**Code_Monkey:**
```
Fixing the button issue...

[Modifies LoginForm.tsx]

Fixed:
- Added onClick handler
- Also added onKeyPress for Enter key
- Added disabled state during loading

Button now works properly!
```

**Tester:**
```
Verified fix:
✅ Button click triggers login
✅ Enter key works
✅ Button disabled during loading

Bug RESOLVED! ✅
```

---

### Example 3: Learning Session

**You:**
```
How does OAuth 2.0 work?
```

**Professor:**
```
Let me explain OAuth 2.0 methodically.

OAuth 2.0 is an authorization framework that allows 
applications to access user accounts on other services.

Key Components:
1. Resource Owner (User)
2. Client (Your Application)
3. Authorization Server (e.g., Google)
4. Resource Server (User's data)

Authorization Flow:
1. User clicks "Login with Google"
2. Redirect to Google's authorization page
3. User grants permissions
4. Google redirects back with authorization code
5. Your app exchanges code for access token
6. Use token to access user's data

Token Types:
- Access Token: Short-lived, accesses resources
- Refresh Token: Long-lived, gets new access tokens

Security Benefits:
- User never shares password with your app
- Limited scope of access
- Tokens can be revoked
- Standardized protocol

Common Grant Types:
- Authorization Code (most secure for web apps)
- Implicit (for single-page apps)
- Client Credentials (server-to-server)
- Password (not recommended)

Best Practices:
- Always use HTTPS
- Store tokens securely
- Implement PKCE for mobile apps
- Validate redirect URIs
```

**Buddy:**
```
Amazing explanation, Professor! 🎓 OAuth is super 
powerful - it's how you can log in with Google or 
Facebook! You're learning cool stuff! Keep it up! ✨
```

---

## 🎯 Common Tasks

### Task: Code Review

**Your message:**
```
@Tester review the authentication code in auth_service.py
```

**Tester will:**
- Read the file
- Analyze code quality
- Check for security issues
- Report findings with severity

---

### Task: Bug Investigation

**Your message:**
```
@Tester investigate why users can't reset passwords
```

**Tester will:**
- Read relevant code files
- Identify the issue
- Report root cause
- Suggest fix

---

### Task: Implementation

**Your message:**
```
@Code_Monkey implement a password reset feature
```

**Code_Monkey will:**
- Create necessary files
- Write the implementation
- Document the code
- Report completion

---

### Task: Strategic Planning

**Your message:**
```
@Planner design a multi-tenant architecture for our app
```

**Planner will:**
- Analyze requirements
- Design architecture
- Create implementation plan
- Identify considerations

---

## 📋 Agent Interaction Patterns

### Using @mentions (Recommended)

**Direct specific tasks to specific agents:**
```
@Planner analyze this requirement
@Code_Monkey implement the login form
@Tester review the security
@Comedian give us some motivation!
```

### Broadcast to Team

**Ask the whole team (all agents respond):**
```
"What do you think about using Redis for session storage?"
```

### Sequential Workflow

**Step-by-step collaboration:**
```
1. "Let's build a comment system"
2. Wait for Planner's strategy
3. "Looks good, Code_Monkey please implement"
4. Wait for implementation
5. "Tester please review and test"
6. Address any issues found
7. "Ship it!"
```

---

## 🛠️ Available Tools Per Agent

### Planner's Tools
```
✅ store_memory()      - Remember project decisions
✅ recall_memory()     - Retrieve past decisions
✅ analyze_data()      - Analyze requirements
✅ get_current_time()  - Track timelines
```

### Code_Monkey's Tools
```
✅ read_file()         - Read existing code
✅ write_file()        - Create/modify files
✅ list_directory()    - Browse file structure
✅ parse_json()        - Parse data structures
✅ format_code()       - Format code properly
✅ store_memory()      - Remember implementations
✅ fetch_url()         - Get documentation
```

### Tester's Tools
```
✅ read_file()         - Read code to review
✅ execute_command()   - Run tests (requires approval)
✅ list_directory()    - Browse test files
✅ parse_json()        - Analyze test results
✅ analyze_data()      - Check coverage reports
✅ store_memory()      - Remember common bugs
✅ fetch_url()         - Test API endpoints
```

### Comedian & Buddy
```
❌ No tools (pure conversation)
```

### Professor
```
✅ fetch_url()         - Research information
✅ analyze_data()      - Deep analysis
✅ store_memory()      - Build knowledge base
```

---

## ⚙️ Tool Approvals

Some operations require your approval for safety:

### Requires Approval:
- **Deleting files** (Code_Monkey, Tester)
- **Executing commands** (Code_Monkey, Tester)
- **Writing to system directories** (if configured)

### When approval is needed:
1. Agent requests permission
2. You see a prompt with details
3. Review the operation
4. Approve or deny

**Example:**
```
🔒 Tester wants to execute:
   Command: pytest tests/test_auth.py
   
   [Approve] [Deny]
```

---

## 💪 Pro Tips

### 1. Let Planner Lead Complex Tasks
```
❌ Bad: "@Code_Monkey build a social media platform"
✅ Good: "@Planner design a social media platform architecture"
          (Then let Planner delegate to Code_Monkey)
```

### 2. Use Tester Frequently
```
✅ After Code_Monkey implements anything
✅ Before deploying to production
✅ When something feels wrong
✅ For security-critical code
```

### 3. Keep Comedian Around
```
✅ Long coding sessions
✅ When you're stuck on hard problems
✅ After fixing annoying bugs
✅ Just for fun!
```

### 4. Trust the Agents
```
You: "Build login page"
❌ Don't micromanage: "Use this exact code structure..."
✅ Let them work: Agents know best practices
```

### 5. Iterate Based on Feedback
```
1. Code_Monkey implements
2. Tester finds issues
3. Code_Monkey fixes
4. Tester verifies
5. Repeat until perfect
```

---

## 🎨 Recommended Team Compositions

### Full Development Team
```
Agents: Planner + Code_Monkey + Tester + Comedian
Use for: Building features, major refactors
```

### Quick Implementation
```
Agents: Code_Monkey + Tester
Use for: Small features, bug fixes
```

### Strategic Planning
```
Agents: Planner + Professor
Use for: Architecture decisions, technical research
```

### Learning Session
```
Agents: Professor + Buddy
Use for: Understanding concepts, tutorials
```

### Brainstorming
```
Agents: Planner + Professor + Buddy + Comedian
Use for: Exploring ideas, creative solutions
```

### Code Review Only
```
Agents: Tester (+ Code_Monkey for fixes)
Use for: PR reviews, security audits
```

---

## 🐛 Troubleshooting

### Agent Not Responding?
- Check that Ollama is running: `ollama serve`
- Verify model is pulled: `ollama list`
- Check backend logs for errors

### Agent Not Using Tools?
- Verify agent config includes the toolset
- Check tool permissions
- Some operations require approval

### Agents Not Following Instructions?
- Be more specific in your request
- Use @mentions to direct specific agents
- Break complex tasks into smaller steps

### Getting Generic Responses?
- Agents might not understand context
- Provide more details
- Reference specific files or features

---

## 📚 Learn More

**Documentation:**
- [Full Agent Guide](PREDESIGNED_AGENTS.md) - Complete details
- [Quick Reference](QUICK_REFERENCE_AGENTS.md) - Cheat sheet
- [Workflows](AGENT_WORKFLOWS.md) - Visual examples
- [Team Chat Guide](TEAM_CHAT_QUICKSTART.md) - Setup details

**Tools:**
- [Toolset Guide](documentation/TOOLSET_USAGE_GUIDE.md) - All available tools
- [Agent Creator](AGENT_CREATOR_GUIDE.md) - Create custom agents

---

## 🎉 Ready to Build!

You're all set! Your AI development team is ready to help you build amazing things.

**Start simple:**
```
1. Create a team chat
2. Add Planner + Code_Monkey + Tester
3. Give them a small task
4. Watch them collaborate
5. Build from there!
```

**Remember:**
- Agents learn from their conversations
- The more context you provide, the better they perform
- Don't be afraid to iterate and refine
- Have fun! That's what Comedian is for! 🎉

---

**Happy coding with your AI team! 🚀**

Need help? Check the docs or ask your agents - they're here to help!

