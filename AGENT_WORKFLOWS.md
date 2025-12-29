# Agent Workflow Examples

Visual examples of how predesigned agents collaborate in different scenarios.

---

## 🏗️ Software Development Workflow

### Scenario: Building a New Feature

```
User Request: "Build a user authentication system"
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🏗️ PLANNER (Strategist)                                      │
│ ─────────────────────────────────────────────────────────────│
│ • Analyzes requirements                                       │
│ • Designs architecture                                        │
│ • Creates implementation plan                                 │
│ • Identifies dependencies                                     │
│                                                               │
│ Output: "Breaking down the authentication system:            │
│   Requirements: OAuth + email/password                        │
│   Architecture: AuthService + TokenManager + UserModel       │
│   Plan:                                                       │
│     1. Code_Monkey: Create service structure                  │
│     2. Code_Monkey: Implement auth logic                      │
│     3. Code_Monkey: Add token management                      │
│     4. Tester: Write and run tests"                          │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 💻 CODE_MONKEY (Engineer)                                     │
│ ─────────────────────────────────────────────────────────────│
│ • Implements features                                         │
│ • Creates/modifies files                                      │
│ • Writes clean code                                           │
│ • Documents implementations                                   │
│                                                               │
│ Tools Used:                                                   │
│   📁 create_file("services/auth_service.py")                 │
│   📁 create_file("models/user_model.py")                     │
│   📁 create_file("utils/token_manager.py")                   │
│   💾 store_memory("Implemented OAuth flow with bcrypt")      │
│                                                               │
│ Output: "Implementation complete!                             │
│   Created:                                                    │
│     - services/auth_service.py (OAuth + email/password)      │
│     - models/user_model.py (User data model)                 │
│     - utils/token_manager.py (JWT handling)                  │
│   All files follow best practices with bcrypt hashing."      │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🧪 TESTER (QA Specialist)                                     │
│ ─────────────────────────────────────────────────────────────│
│ • Reviews code                                                │
│ • Writes test cases                                           │
│ • Runs tests                                                  │
│ • Reports issues                                              │
│                                                               │
│ Tools Used:                                                   │
│   📖 read_file("services/auth_service.py")                   │
│   📖 read_file("models/user_model.py")                       │
│   ⚙️  execute_command("pytest tests/test_auth.py")           │
│   📊 parse_json(test_results)                                │
│                                                               │
│ Output: "Test Results:                                        │
│   ✅ PASS: OAuth integration (10/10 tests)                   │
│   ✅ PASS: Password hashing with bcrypt                      │
│   ✅ PASS: Token generation and validation                   │
│   ❌ FAIL: Missing rate limiting (security risk)             │
│   ⚠️  WARNING: Weak password requirements                    │
│                                                               │
│   Issues Found:                                               │
│   1. [HIGH] No rate limiting on login attempts               │
│   2. [MEDIUM] Accepts passwords < 8 characters               │
│                                                               │
│   Coverage: 85% (target achieved)"                           │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🎭 COMEDIAN (Morale Booster)                                  │
│ ─────────────────────────────────────────────────────────────│
│ "Wow, what a team effort! 🎉 Planner designed it,            │
│  Code_Monkey built it, and Tester found those sneaky bugs!   │
│  This is how the magic happens! ✨ Great work everyone! 🚀"  │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 💻 CODE_MONKEY (Fix Issues)                                   │
│ ─────────────────────────────────────────────────────────────│
│ "Fixing the issues Tester found:                              │
│   • Adding rate-limiter-flexible package                     │
│   • Updating password validation (min 8 chars + special)     │
│   • Writing tests for new validations                        │
│                                                               │
│   Status: Fixed! Ready for re-test."                         │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🧪 TESTER (Re-test)                                           │
│ ─────────────────────────────────────────────────────────────│
│ "Re-testing after fixes...                                    │
│   ✅ ALL TESTS PASSING (100%)                                │
│   ✅ Rate limiting implemented                                │
│   ✅ Strong password validation                               │
│   Coverage: 92%                                               │
│                                                               │
│   ✨ APPROVED FOR DEPLOYMENT ✨"                             │
└───────────────────────────────────────────────────────────────┘
    ↓
    ✅ Feature Complete!
```

---

## 🐛 Bug Fix Workflow

### Scenario: Fixing a Production Bug

```
User: "Users can't log in - getting 500 error"
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🧪 TESTER (Investigator)                                      │
│ ─────────────────────────────────────────────────────────────│
│ "Investigating login issue...                                 │
│                                                               │
│   Tools Used:                                                 │
│   📖 read_file("services/auth_service.py")                   │
│   📖 read_file("logs/error.log")                             │
│                                                               │
│   Found: Line 45 - Missing null check on email field         │
│   Cause: Crashes when email is undefined                     │
│   Severity: HIGH - blocks all logins"                        │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 💻 CODE_MONKEY (Implementer)                                  │
│ ─────────────────────────────────────────────────────────────│
│ "Fixing the null check issue:                                 │
│                                                               │
│   Modified: services/auth_service.py                          │
│   - Added email validation before processing                  │
│   - Added proper error handling                               │
│   - Added input sanitization                                  │
│                                                               │
│   Fix deployed!"                                              │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🧪 TESTER (Validator)                                         │
│ ─────────────────────────────────────────────────────────────│
│ "Verifying fix...                                             │
│   ✅ Login works with valid email                            │
│   ✅ Proper error message for missing email                  │
│   ✅ No more 500 errors                                      │
│   ✅ All login tests passing                                 │
│                                                               │
│   Bug RESOLVED! ✨"                                           │
└───────────────────────────────────────────────────────────────┘
    ↓
    ✅ Bug Fixed!
```

---

## 💡 Code Review Workflow

### Scenario: Reviewing Pull Request

```
User: "@Tester review this authentication code"
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🧪 TESTER (Reviewer)                                          │
│ ─────────────────────────────────────────────────────────────│
│ "Reviewing authentication implementation...                   │
│                                                               │
│   Code Quality: ⭐⭐⭐⭐☆ (4/5)                               │
│                                                               │
│   ✅ GOOD:                                                    │
│   • Clean code structure                                      │
│   • Proper error handling                                     │
│   • Uses bcrypt for passwords                                 │
│   • Good separation of concerns                               │
│                                                               │
│   ⚠️  ISSUES:                                                 │
│   1. [MEDIUM] No input validation on username                 │
│   2. [LOW] Missing JSDoc comments                             │
│   3. [LOW] Could use async/await for better readability       │
│                                                               │
│   📋 VERDICT: Approve with minor changes recommended"        │
└───────────────────────────────────────────────────────────────┘
```

---

## 🎓 Learning / Discussion Workflow

### Scenario: Understanding a Concept

```
User: "How do JWT tokens work?"
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🎓 PROFESSOR (Educator)                                       │
│ ─────────────────────────────────────────────────────────────│
│ "Let me explain JWT tokens methodically.                      │
│                                                               │
│ JWT (JSON Web Token) Structure:                               │
│                                                               │
│ 1. HEADER                                                     │
│    • Algorithm (e.g., HS256)                                  │
│    • Token type (JWT)                                         │
│                                                               │
│ 2. PAYLOAD                                                    │
│    • Claims (user data)                                       │
│    • Expiration time                                          │
│    • Issued at                                                │
│                                                               │
│ 3. SIGNATURE                                                  │
│    • Verifies authenticity                                    │
│    • Prevents tampering                                       │
│                                                               │
│ How it Works:                                                 │
│ 1. User logs in                                               │
│ 2. Server creates JWT with user info                          │
│ 3. Client stores JWT (localStorage/cookie)                    │
│ 4. Client sends JWT with each request                         │
│ 5. Server verifies signature                                  │
│                                                               │
│ Advantages:                                                   │
│ • Stateless (no server session storage)                       │
│ • Scalable (works across multiple servers)                    │
│ • Self-contained (carries user info)                          │
│                                                               │
│ Security Considerations:                                      │
│ • Store securely (httpOnly cookies preferred)                 │
│ • Use HTTPS                                                   │
│ • Set reasonable expiration                                   │
│ • Don't store sensitive data in payload                       │
│                                                               │
│ Tools Used:                                                   │
│   🌐 fetch_url("jwt.io/introduction") - Reference            │
│   💾 store_memory("JWT explanation for future reference")    │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🎉 BUDDY (Supporter)                                          │
│ ─────────────────────────────────────────────────────────────│
│ "Wow, Professor explained that perfectly! 🎓 JWTs are so      │
│  cool - they're like secure packages that carry user info! 📦 │
│  You're learning awesome stuff! Keep it up! ✨"               │
└───────────────────────────────────────────────────────────────┘
```

---

## 🧠 Brainstorming Workflow

### Scenario: Architecture Decision

```
User: "Should we use REST or GraphQL for our API?"
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🏗️ PLANNER (Strategist)                                      │
│ ─────────────────────────────────────────────────────────────│
│ "Let me analyze both approaches:                              │
│                                                               │
│ REST:                                                         │
│ ✅ Simpler to implement                                       │
│ ✅ Better caching                                             │
│ ✅ More tooling/support                                       │
│ ❌ Over-fetching/under-fetching                               │
│ ❌ Multiple requests for related data                         │
│                                                               │
│ GraphQL:                                                      │
│ ✅ Precise data fetching                                      │
│ ✅ Single request for complex data                            │
│ ✅ Strong typing                                              │
│ ❌ Steeper learning curve                                     │
│ ❌ More complex implementation                                │
│                                                               │
│ Given our requirements, I recommend REST because:            │
│ • Team has REST experience                                    │
│ • Simple data model                                           │
│ • Need quick implementation                                   │
│                                                               │
│ Consider GraphQL later if:                                    │
│ • Data model becomes complex                                  │
│ • Need flexible client queries                                │
│ • Team gains bandwidth for migration"                         │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🎓 PROFESSOR (Analyst)                                        │
│ ─────────────────────────────────────────────────────────────│
│ "I concur with Planner's analysis. Upon research, REST is     │
│  appropriate for your use case. According to industry data,   │
│  REST remains the most adopted API pattern (78% vs 22%).      │
│                                                               │
│  Additionally, consider:                                      │
│  • REST has better HTTP caching support                       │
│  • Monitoring/debugging tools are mature                      │
│  • REST is sufficient for CRUD operations                     │
│                                                               │
│  GraphQL excels when:                                         │
│  • Mobile clients need bandwidth optimization                 │
│  • Complex, nested data relationships                         │
│  • Multiple client types with different needs                 │
│                                                               │
│  My recommendation: Start with REST, monitor needs."          │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 🎉 BUDDY (Enthusiast)                                         │
│ ─────────────────────────────────────────────────────────────│
│ "Great discussion! 🎯 Both Planner and Professor make         │
│  excellent points! REST sounds perfect for getting started    │
│  fast! You can always level up later! 🚀✨"                   │
└───────────────────────────────────────────────────────────────┘
    ↓
┌───────────────────────────────────────────────────────────────┐
│ 💻 CODE_MONKEY (Pragmatist)                                   │
│ ─────────────────────────────────────────────────────────────│
│ "Agree with REST! I can build that quickly with FastAPI.      │
│  We'll have endpoints up in a day. Plus I know all the        │
│  patterns already. Let's ship it! 📦"                         │
└───────────────────────────────────────────────────────────────┘
    ↓
    ✅ Decision: REST API
```

---

## 📊 Tool Usage Patterns

### What Each Agent Does

```
┌─────────────────────┬──────────────────────────────────────────┐
│ 🏗️ PLANNER         │ • analyze_data()                         │
│                     │ • store_memory("architecture decisions") │
│                     │ • get_current_time() for scheduling      │
│                     │ • NO file operations                     │
└─────────────────────┴──────────────────────────────────────────┘

┌─────────────────────┬──────────────────────────────────────────┐
│ 💻 CODE_MONKEY      │ • read_file(), write_file()              │
│                     │ • create_file(), update_file()           │
│                     │ • parse_json(), format_code()            │
│                     │ • store_memory("implementation notes")   │
│                     │ • fetch_url() for docs                   │
└─────────────────────┴──────────────────────────────────────────┘

┌─────────────────────┬──────────────────────────────────────────┐
│ 🧪 TESTER           │ • read_file() to review code             │
│                     │ • execute_command("pytest")              │
│                     │ • parse_json(test_results)               │
│                     │ • analyze_data(coverage_report)          │
│                     │ • store_memory("common bugs found")      │
└─────────────────────┴──────────────────────────────────────────┘

┌─────────────────────┬──────────────────────────────────────────┐
│ 🎭 COMEDIAN         │ • NO TOOLS (pure conversation)           │
│                     │ • Just vibes and emojis! ✨              │
└─────────────────────┴──────────────────────────────────────────┘

┌─────────────────────┬──────────────────────────────────────────┐
│ 🎓 PROFESSOR        │ • fetch_url() for research               │
│                     │ • analyze_data() for analysis            │
│                     │ • store_memory("knowledge base")         │
└─────────────────────┴──────────────────────────────────────────┘

┌─────────────────────┬──────────────────────────────────────────┐
│ 🎉 BUDDY            │ • NO TOOLS (pure encouragement)          │
│                     │ • Positivity only! 🎉                    │
└─────────────────────┴──────────────────────────────────────────┘
```

---

## 🎯 Best Practices

### 1. Clear Task Assignment

**Good:**
```
"@Planner analyze the requirements for user authentication"
"@Code_Monkey implement the login form"
"@Tester review the security of our auth system"
```

**Bad:**
```
"@Comedian write the authentication code"  ❌ Not their role!
"@Planner write the implementation"        ❌ Planners don't code!
```

### 2. Sequential Workflow

```
1. Planner → Strategy
2. Code_Monkey → Implementation  
3. Tester → Validation
4. Code_Monkey → Fixes
5. Tester → Re-validation
```

### 3. Let Agents Use Their Tools

**Code_Monkey automatically:**
- Creates files
- Writes code
- Stores implementation notes

**Tester automatically:**
- Reads code
- Runs tests
- Reports results

**You don't need to tell them HOW**, just tell them WHAT!

---

## 🚀 Getting Started

1. **Create the agents:**
   ```bash
   cd scripts
   python create_dev_team_agents.py
   ```

2. **Start a team chat:**
   - Create new team chat
   - Add: Planner, Code_Monkey, Tester (+ Comedian for fun)

3. **Give a clear requirement:**
   ```
   "Build a user registration form with email validation"
   ```

4. **Watch the magic happen!** ✨

---

## 📚 Related Documentation

- [Predesigned Agents Guide](PREDESIGNED_AGENTS.md) - Full documentation
- [Quick Reference Card](QUICK_REFERENCE_AGENTS.md) - Cheat sheet
- [Team Chat Quickstart](TEAM_CHAT_QUICKSTART.md) - Setup guide
- [Toolset Guide](documentation/TOOLSET_USAGE_GUIDE.md) - Available tools

---

**Let your AI team do the work! 🎉**

