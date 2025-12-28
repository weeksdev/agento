"""LiteLLM client for multi-provider LLM integration."""
import os
from typing import List, Dict, Any, Optional, AsyncIterator
from litellm import acompletion
from app.config import settings


class LLMClient:
    """Client for interacting with various LLM providers via LiteLLM."""
    
    def __init__(self):
        """Initialize LLM client."""
        # Set environment variables for LiteLLM
        if settings.OPENAI_API_KEY:
            os.environ["OPENAI_API_KEY"] = settings.OPENAI_API_KEY
        if settings.ANTHROPIC_API_KEY:
            os.environ["ANTHROPIC_API_KEY"] = settings.ANTHROPIC_API_KEY
        if settings.OLLAMA_BASE_URL:
            os.environ["OLLAMA_API_BASE"] = settings.OLLAMA_BASE_URL
    
    def get_available_models(self) -> List[str]:
        """
        Get list of available models.
        
        Returns:
            List of available model identifiers
        """
        return settings.AVAILABLE_MODELS
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        stream: bool = False,
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> Any:
        """
        Send a chat request to the LLM.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model to use (defaults to settings.DEFAULT_MODEL)
            stream: Whether to stream the response
            tools: Optional list of tool definitions for function calling
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Response from LLM (dict if not streaming, AsyncIterator if streaming)
        """
        model = model or settings.DEFAULT_MODEL
        
        kwargs = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream,
        }
        
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
            
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        
        try:
            response = await acompletion(**kwargs)
            return response
        except Exception as e:
            print(f"Error calling LLM: {e}")
            raise
    
    async def stream_chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> AsyncIterator[str]:
        """
        Stream chat response token by token.
        
        Args:
            messages: List of message dicts
            model: Model to use
            tools: Optional tools for function calling
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            
        Yields:
            Individual tokens as they arrive
        """
        response = await self.chat(
            messages=messages,
            model=model,
            stream=True,
            tools=tools,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        async for chunk in response:
            # Extract token from chunk
            if hasattr(chunk, 'choices') and len(chunk.choices) > 0:
                delta = chunk.choices[0].delta
                if hasattr(delta, 'content') and delta.content:
                    yield delta.content
                # Handle tool calls if present
                elif hasattr(delta, 'tool_calls') and delta.tool_calls:
                    # For now, we'll handle tools synchronously
                    # In future, can implement async tool execution
                    pass
    
    async def chat_with_history(
        self,
        conversation_history: List[Dict[str, str]],
        new_message: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        stream: bool = False,
    ) -> Any:
        """
        Chat with conversation history.
        
        Args:
            conversation_history: Previous messages
            new_message: New user message
            system_prompt: Optional system prompt
            model: Model to use
            stream: Whether to stream response
            
        Returns:
            LLM response
        """
        messages = []
        
        # Add system prompt if provided
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        # Add conversation history
        messages.extend(conversation_history)
        
        # Add new message
        messages.append({
            "role": "user",
            "content": new_message
        })
        
        return await self.chat(messages=messages, model=model, stream=stream)


# Global LLM client instance
llm_client = LLMClient()

