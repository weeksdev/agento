# Available LLM Models

This document lists all verified models available in the multi-agent chat platform.

## Ollama Models (Local)

All model names verified from [ollama.com/library](https://ollama.com/library)

### Coding Models

| Model Name | Description | Pull Command | Context Length |
|------------|-------------|--------------|----------------|
| `ollama/yi-coder` | Yi Coder 9B - Supports 52 programming languages | `ollama pull yi-coder` | 128K tokens |
| `ollama/codellama` | Meta's Code Llama - Specialized for code generation | `ollama pull codellama` | 16K tokens |
| `ollama/deepseek-coder` | DeepSeek Coder - Advanced coding assistant | `ollama pull deepseek-coder` | 16K tokens |
| `ollama/qwen2.5-coder` | Qwen 2.5 Coder - Powerful multilingual coder | `ollama pull qwen2.5-coder` | 32K tokens |
| `ollama/starcoder2` | StarCoder2 by BigCode - Code completion | `ollama pull starcoder2` | 16K tokens |

### General Purpose Models

| Model Name | Description | Pull Command | Context Length |
|------------|-------------|--------------|----------------|
| `ollama/llama3` | Llama 3 - Latest Meta model | `ollama pull llama3` | 8K tokens |
| `ollama/llama2` | Llama 2 - Stable general purpose | `ollama pull llama2` | 4K tokens |

## Cloud Models (API Required)

### OpenAI

| Model Name | Description | API Key Required |
|------------|-------------|------------------|
| `gpt-4` | GPT-4 - Most capable | `OPENAI_API_KEY` |
| `gpt-4-turbo` | GPT-4 Turbo - Faster, cheaper | `OPENAI_API_KEY` |
| `gpt-3.5-turbo` | GPT-3.5 Turbo - Fast and efficient | `OPENAI_API_KEY` |

### Anthropic

| Model Name | Description | API Key Required |
|------------|-------------|------------------|
| `claude-3-5-sonnet-20241022` | Claude 3.5 Sonnet - Latest, most capable | `ANTHROPIC_API_KEY` |
| `claude-3-opus-20240229` | Claude 3 Opus - Most capable v3 | `ANTHROPIC_API_KEY` |
| `claude-3-sonnet-20240229` | Claude 3 Sonnet - Balanced | `ANTHROPIC_API_KEY` |

## How to Use

### 1. Pull Ollama Models

```bash
# Pull a coding model
ollama pull yi-coder

# Pull multiple models
ollama pull codellama
ollama pull qwen2.5-coder
ollama pull deepseek-coder
```

### 2. Configure API Keys (Optional)

Edit `backend/.env`:

```bash
# For OpenAI models
OPENAI_API_KEY=sk-...

# For Anthropic models
ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Create Agents

Use the API or seed script to create agents with these models:

```bash
curl -X POST http://localhost:8000/api/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Yi Coder Assistant",
    "model": "ollama/yi-coder",
    "system_prompt": "You are an expert coding assistant."
  }'
```

### 4. List Available Models

```bash
curl http://localhost:8000/api/llm/models
```

## Model Recommendations

### For Code Generation
1. **yi-coder** - Best for multi-language support (52 languages)
2. **qwen2.5-coder** - Excellent for complex coding tasks
3. **codellama** - Great for general code generation

### For General Chat
1. **llama3** - Latest and most capable local model
2. **gpt-4** - Best overall (requires API key)
3. **claude-3-5-sonnet** - Excellent reasoning (requires API key)

### For Fast Responses
1. **llama2** - Quick local responses
2. **gpt-3.5-turbo** - Fast cloud responses (requires API key)

## Notes

- All `ollama/*` models run locally and require no API keys
- Cloud models require valid API keys in `.env`
- Model performance depends on your hardware (RAM, GPU)
- Larger models (70B+) require significant RAM (64GB+)
- Default model sizes are optimized for consumer hardware

## Verification

All model names have been verified against:
- [Ollama Official Library](https://ollama.com/library)
- [Yi-Coder GitHub](https://github.com/01-ai/Yi-Coder)
- OpenAI and Anthropic official documentation

Last updated: December 28, 2024

