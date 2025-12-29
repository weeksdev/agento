"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""
    
    # Database
    DATABASE_URL: str = "postgresql://admin:password@localhost:5432/chatbot"
    
    # LLM Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    DEFAULT_MODEL: str = "ollama/llama2"
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    
    # Available Models (verified from ollama.com/library)
    AVAILABLE_MODELS: List[str] = [
        "ollama/llama3",
        "ollama/llama2",
        "ollama/yi-coder",           # Yi-Coder 9B (supports 52 languages, 128K context)
        "ollama/codellama",          # Meta's Code Llama
        "ollama/deepseek-coder",     # DeepSeek Coder
        "ollama/qwen2.5-coder",      # Qwen 2.5 Coder (newer version)
        "ollama/starcoder2",         # StarCoder2 by BigCode
        "gpt-4",
        "gpt-3.5-turbo",
        "gpt-4-turbo",
        "claude-3-opus-20240229",
        "claude-3-sonnet-20240229",
        "claude-3-5-sonnet-20241022",
        "gemini/gemini-1.5-flash",   # Google Gemini 1.5 Flash (cheapest, free tier available)
        "gemini/gemini-1.5-pro",     # Google Gemini 1.5 Pro
    ]
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Development
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

