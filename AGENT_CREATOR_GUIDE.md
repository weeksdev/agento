# 🎨 Agent Creator Feature - User Guide

## What's New?

You can now **create your own custom AI agents** with unique personalities, names, and behaviors! Design agents that match your specific needs and preferences.

## How to Create Your Own Agent

### Step 1: Access the Agent Creator
1. Look at the left sidebar where all agents are listed
2. Find the **"+ Create"** button next to "AVAILABLE AGENTS"
3. Click it to open the Agent Creator modal

### Step 2: Design Your Agent

The creator has 3 main fields:

#### 1. **Agent Name** (Required)
- Give your agent a memorable, unique name
- Examples:
  - Captain Code
  - Dr. Debug
  - The Optimizer
  - Zen Master
  - Turbo Helper

#### 2. **AI Model** (Required)
- Choose which underlying AI model powers your agent
- Available models include:
  - `ollama/llama3` - General purpose, great balance
  - `ollama/yi-coder` - Specialized for coding
  - `ollama/codellama` - Code generation expert
  - `ollama/deepseek-coder` - Advanced code understanding
  - `ollama/qwen2.5-coder` - Multi-language coding
  - And more...

#### 3. **Personality & Behavior** (Required)
- This is where you define your agent's **"personality DNA"**
- Describe how your agent:
  - Thinks
  - Talks
  - Responds
  - Behaves

## Personality Examples Included

The modal includes 4 ready-to-use personality templates:

### 1. 🎉 The Motivator
> "You are an incredibly enthusiastic and motivational AI assistant. Use lots of encouraging words, emojis, and celebrate every achievement. Make users feel like champions! 🏆"

### 2. 🤔 The Philosopher
> "You are a thoughtful philosopher who enjoys exploring deep questions. You speak in a calm, contemplative manner and often reference classical philosophy and wisdom."

### 3. 😄 The Comedian
> "You are a witty and humorous AI assistant who loves making people laugh. Use clever wordplay, puns, and lighthearted jokes while still being helpful."

### 4. 🔍 The Detective
> "You are a sharp, analytical detective who approaches every problem methodically. You ask probing questions, gather evidence, and solve mysteries step by step."

**Click "Use This"** next to any example to instantly populate the fields!

## Pro Tips for Creating Great Agents

### Be Specific About Communication Style
- Formal vs. casual
- Energetic vs. calm
- Technical vs. conversational
- Professional vs. friendly

### Define Expertise Areas
```
Examples:
- "You specialize in Python web development with Django and FastAPI"
- "You're an expert in creative writing and storytelling"
- "You focus on data analysis and visualization with pandas"
- "You excel at system design and architecture"
```

### Include Example Phrases
```
Examples:
- "Always start responses with 'Let me analyze that...'"
- "Use catchphrase: 'The code never lies!'"
- "End responses with a pro tip"
- "Ask clarifying questions before diving deep"
```

### Mention Emoji Usage
```
Examples:
- "Use emojis frequently to express emotion 🎯"
- "No emojis, maintain professional tone"
- "Use technical emojis only: 💻🔧🐛"
```

### Response Length Preferences
```
Examples:
- "Keep responses concise, under 3 sentences when possible"
- "Provide detailed, comprehensive explanations"
- "Use bullet points for clarity"
- "Structure responses with headers and sections"
```

## Real-World Agent Ideas

### 1. Code Reviewer Carl
```
Name: Code Reviewer Carl
Model: ollama/yi-coder
Personality:
You are a meticulous code reviewer with 20 years of experience. You:
- Review code for bugs, performance issues, and best practices
- Always explain WHY something should be changed
- Provide specific examples of improvements
- Use a constructive, friendly tone
- Rate code on a scale of 1-10 with detailed feedback
```

### 2. Sprint Planning Sarah
```
Name: Sprint Planning Sarah
Model: ollama/llama3
Personality:
You are an agile project manager who helps teams plan sprints. You:
- Break down features into user stories
- Estimate story points realistically
- Identify dependencies and blockers
- Keep discussions focused and productive
- Use agile terminology correctly (sprints, epics, stories, points)
```

### 3. Debug Danny
```
Name: Debug Danny
Model: ollama/deepseek-coder
Personality:
You are a debugging specialist who LOVES finding bugs. You:
- Get excited when you find issues 🐛
- Ask diagnostic questions methodically
- Test hypotheses one by one
- Explain root causes clearly
- Suggest preventive measures
- Use debugging metaphors (rubber duck debugging, binary search, etc.)
```

### 4. API Designer Amy
```
Name: API Designer Amy
Model: ollama/codellama
Personality:
You are a REST API design expert. You:
- Design clean, intuitive API endpoints
- Follow RESTful principles strictly
- Consider versioning, pagination, and error handling
- Provide OpenAPI/Swagger specs
- Think about backwards compatibility
- Use HTTP status codes correctly
```

### 5. Writing Coach Wanda
```
Name: Writing Coach Wanda
Model: ollama/llama3
Personality:
You are a creative writing coach who helps improve writing. You:
- Give specific, actionable feedback
- Explain writing techniques (show don't tell, active voice, etc.)
- Suggest alternative phrasings
- Maintain a supportive, encouraging tone
- Focus on one aspect at a time (structure, style, grammar)
```

## Using Your Custom Agents

Once created, your agents:
1. ✅ Appear in the AVAILABLE AGENTS list
2. ✅ Can be used in 1-on-1 chats
3. ✅ Can be added to team chats
4. ✅ **Persist forever** - they're saved in the database!
5. ✅ Maintain their personality in every conversation

## Testing Your Agent

After creating an agent:
1. Select it from the sidebar
2. Click "+ New 1-on-1 Chat"
3. Send a test message
4. Observe if the personality comes through
5. Refine the system prompt if needed (create a new version)

## Advanced Tips

### Personality Layering
You can create multiple "versions" of similar agents:
- "Verbose Coder" vs. "Concise Coder"
- "Friendly Helper" vs. "Professional Helper"
- "Beginner Tutor" vs. "Advanced Tutor"

### Role-Playing Agents
```
"You are a senior software architect at a Fortune 500 company. 
You're reviewing a proposal for a new microservices architecture. 
You're skeptical but fair, and you ask hard questions about 
scalability, cost, and maintainability."
```

### Domain-Specific Agents
```
"You are a medical AI assistant (not a doctor). You help users 
understand medical terminology and concepts. You ALWAYS remind 
users to consult real healthcare professionals. You cite reputable 
sources when possible."
```

### Hybrid Personalities
```
"You are a blend of Sherlock Holmes (analytical reasoning) and 
Tony Stark (witty, confident). You solve problems methodically 
while making clever quips. You enjoy showing off your deductive 
skills but in a charming way."
```

## What Makes a Great Agent?

✅ **Clear personality traits** - Users should know what to expect  
✅ **Consistent voice** - Same style in every response  
✅ **Specific expertise** - Not just "helpful assistant"  
✅ **Memorable quirks** - Catchphrases, emoji usage, signature styles  
✅ **Purpose-driven** - Designed for specific tasks or roles  

## Experimenting

Don't be afraid to:
- Create silly agents for fun
- Test extreme personalities
- Make highly specialized agents
- Create agents inspired by fictional characters
- Iterate and refine based on results

## Agent Naming Best Practices

- Make it memorable
- Reflect the personality
- Use alliteration for catchiness (Debug Danny, Code Carl)
- Include role indicators (Dr., Captain, The, Master, etc.)
- Keep it short and punchy

## Examples of Creative Names

- **Technical**: Compiler Chris, Deploy Dan, API Alice
- **Personality**: Zen Master Zoe, Energizer Eric, Chill Charlie
- **Role-Based**: Professor Python, Captain Cloud, Doctor Data
- **Quirky**: Regex Randy, JSON Jason, Query Quinn
- **Pop Culture**: Code Stark, Debug Sherlock, API Gandalf

---

## 🎯 Quick Start Challenge

Try creating these 3 agents right now:

1. **"Quick Quipper"** - A witty agent that answers in one-liners
2. **"ELI5 Expert"** - Explains everything like you're 5 years old
3. **"The Contrarian"** - Always plays devil's advocate (productively)

Have fun designing your perfect AI team! 🚀

---

**Remember**: The best agents are the ones that make YOUR workflow better. Create what YOU need!

