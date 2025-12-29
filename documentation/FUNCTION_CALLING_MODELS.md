# Function Calling Support in Local Models

## 🚨 Critical Issue Discovered
**Most Ollama models do NOT support function calling natively!**

During testing, we discovered that base Llama 3.0 models do not support function calling/tool use. The agent appears to "describe" what it would do with tools, but never actually invokes them.

## ✅ Models That Support Function Calling

### **Recommended for Ollama (Tested & Working)**

| Model | Command | Size | Notes |
|-------|---------|------|-------|
| **Mistral 7B** | `ollama pull mistral` | ~4GB | ⭐ Best lightweight option |
| **Llama 3.1 8B** | `ollama pull llama3.1` | ~4.7GB | Upgrade from Llama 3.0 |
| **Llama 3.2 3B** | `ollama pull llama3.2` | ~2GB | Smallest with tool support |
| **Command R** | `ollama pull command-r` | ~20GB | Excellent tool use |
| **Command R+** | `ollama pull command-r-plus` | ~52GB | Best quality |
| **Qwen 2.5** | `ollama pull qwen2.5` | ~4.7GB | Good for code + tools |

### **❌ Models That DON'T Support Function Calling**

- **Llama 3.0** (`llama3:latest`) - No tool support!
- **Llama 2** (`llama2`) - No tool support
- **CodeLlama** (`codellama`) - No tool support
- **DeepSeek Coder** (`deepseek-coder`) - No native tool support
- **Yi Coder** (`yi-coder`) - No native tool support

## 🔧 Setup Instructions

### Quick Start

```bash
# Pull Mistral (best lightweight option)
ollama pull mistral

# Or pull Llama 3.1 (upgrade from 3.0)
ollama pull llama3.1
```

### Create an Agent with Tools

```bash
curl -X POST http://localhost:8000/api/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Tool-Enabled Assistant",
    "model": "ollama/mistral",
    "system_prompt": "You are a helpful assistant with access to various tools.",
    "config": {
      "enabled_toolsets": ["time_tools", "filesystem_tools", "system_tools"],
      "tool_permissions": {
        "filesystem": {
          "allowed_paths": ["/tmp"]
        }
      }
    }
  }'
```

## 🧪 Testing Function Calling

### Test 1: Time Tool
```
User: "What time is it?"
Expected: Agent calls get_current_time() tool
```

### Test 2: File Operations
```
User: "Create a file at /tmp/test.txt with content 'Hello World'"
Expected: Agent calls create_file() tool
```

### Test 3: System Info
```
User: "What operating system am I using?"
Expected: Agent calls get_system_info() tool
```

## 🐛 Known Issues

### Issue 1: Tool Descriptions Instead of Calls
**Symptom**: Agent says "I've used my file operation tools..." but no actual tool execution happens.

**Cause**: Model doesn't support function calling (e.g., using Llama 3.0 instead of 3.1)

**Fix**: Switch to a supported model like Mistral or Llama 3.1

### Issue 2: No Tool Output in Backend Logs
**Symptom**: No "Executing tool..." messages in backend logs

**Cause**: Tools not being passed to LLM, or model ignoring them

**Fix**: 
1. Verify model supports function calling
2. Check agent config has `enabled_toolsets`
3. Ensure LLM client is passing tools correctly

## 📊 Model Comparison

| Model | Function Calling | Speed | Quality | Size | Best For |
|-------|-----------------|-------|---------|------|----------|
| Mistral 7B | ✅ Excellent | Fast | Good | 4GB | General purpose |
| Llama 3.1 8B | ✅ Good | Fast | Excellent | 4.7GB | Balanced |
| Llama 3.2 3B | ✅ Basic | Very Fast | Fair | 2GB | Resource-constrained |
| Command R | ✅ Excellent | Medium | Excellent | 20GB | Complex tasks |
| Llama 3.0 | ❌ None | Fast | Good | 4.7GB | Chat only (no tools) |
| CodeLlama | ❌ None | Fast | Excellent | 7GB | Code generation only |

## 🔗 Additional Resources

### Specialized Function Calling Models

These require custom setup but offer superior function calling:

1. **Granite-20B-FunctionCalling**
   - Best open-source function calling model
   - Top performer on Berkeley Function Calling Leaderboard
   - Requires: Custom model loading

2. **NexusRaven 13B**
   - 95% success rate on function calling tasks
   - Specialized for tool use
   - Requires: HuggingFace model loading

3. **Callama (Llama 3 fine-tune)**
   - Fine-tuned specifically for function calling
   - Repository: https://github.com/unclecode/callama
   - Requires: Custom fine-tuned model

## 💡 Best Practices

1. **Always use Mistral or Llama 3.1+ for tool-enabled agents**
2. **Test tool calling before deploying**
3. **Check backend logs to verify tool execution**
4. **Set appropriate tool permissions in agent config**
5. **Use specific system prompts that mention tool availability**

## 🚀 Future Improvements

- [ ] Add automatic model compatibility checking
- [ ] Provide clear UI warnings when using incompatible models
- [ ] Add tool execution logs to conversation UI
- [ ] Implement tool call approval workflow for sensitive operations
- [ ] Add support for Granite and NexusRaven models

## 📝 Update Log

- **2025-12-28**: Initial discovery that Llama 3.0 doesn't support function calling
- **2025-12-28**: Tested and verified Mistral 7B supports function calling
- **2025-12-28**: Created comprehensive model compatibility guide

