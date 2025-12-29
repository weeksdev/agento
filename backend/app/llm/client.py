"""LiteLLM client for multi-provider LLM integration."""
import os
import json
from typing import List, Dict, Any, Optional, AsyncIterator
from uuid import UUID
import litellm
from litellm import acompletion
from app.config import settings
from app.llm.tools import tool_registry, tool_executor

# Enable Gemini function calling support via prompt injection
# Gemini through LiteLLM requires converting functions to prompts
litellm.add_function_to_prompt = True  
litellm.drop_params = True  # Drop unsupported params instead of erroring
litellm.set_verbose = True  # Enable verbose logging for debugging


class LLMClient:
    """Client for interacting with various LLM providers via LiteLLM."""
    
    def __init__(self):
        """Initialize LLM client."""
        # Set environment variables for LiteLLM
        if settings.OPENAI_API_KEY:
            os.environ["OPENAI_API_KEY"] = settings.OPENAI_API_KEY
        if settings.ANTHROPIC_API_KEY:
            os.environ["ANTHROPIC_API_KEY"] = settings.ANTHROPIC_API_KEY
        if settings.GEMINI_API_KEY:
            os.environ["GEMINI_API_KEY"] = settings.GEMINI_API_KEY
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
    
    async def chat_with_tools(
        self,
        messages: List[Dict[str, str]],
        agent_id: UUID,
        agent_config: Optional[Dict[str, Any]] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_iterations: int = 10,
    ) -> Dict[str, Any]:
        """
        Chat with tool execution support.
        
        Args:
            messages: Conversation messages
            agent_id: Agent ID for tool execution
            agent_config: Agent configuration with tool permissions
            model: Model to use
            temperature: Sampling temperature
            max_iterations: Maximum tool execution iterations
            
        Returns:
            Final response with tool execution history
        """
        # Get available tools for this agent
        tools = tool_registry.get_tools_for_agent(agent_config) if agent_config else []
        
        conversation_messages = messages.copy()
        tool_executions = []
        iterations = 0
        
        while iterations < max_iterations:
            iterations += 1
            
            # Call LLM with tools
            response = await self.chat(
                messages=conversation_messages,
                model=model,
                tools=tools if tools else None,
                temperature=temperature,
                stream=False
            )
            
            # Check if LLM wants to use tools
            if not hasattr(response, 'choices') or len(response.choices) == 0:
                break
            
            choice = response.choices[0]
            message = choice.message
            
            # Check for tool calls
            if not hasattr(message, 'tool_calls') or not message.tool_calls:
                # No more tool calls, return final response
                return {
                    "content": message.content if hasattr(message, 'content') else "",
                    "tool_executions": tool_executions,
                    "iterations": iterations,
                    "finish_reason": choice.finish_reason if hasattr(choice, 'finish_reason') else "stop"
                }
            
            # Execute tool calls
            tool_results = []
            tool_call_entries = []
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                raw_arguments = tool_call.function.arguments
                
                # Parse arguments (support LiteLLM prompt-based tool calls)
                try:
                    if isinstance(raw_arguments, str):
                        arguments = json.loads(raw_arguments)
                    else:
                        arguments = raw_arguments
                except json.JSONDecodeError:
                    arguments = {}

                # Handle prompt-injected tool calls where name/args are nested
                if not tool_name and isinstance(arguments, dict):
                    nested_name = arguments.get("name")
                    nested_args = arguments.get("arguments")
                    if nested_name:
                        tool_name = nested_name
                        if isinstance(nested_args, dict):
                            arguments = nested_args
                        elif isinstance(nested_args, str):
                            try:
                                arguments = json.loads(nested_args)
                            except json.JSONDecodeError:
                                arguments = {}
                
                # Execute tool
                result = await tool_executor.execute_tool(
                    tool_name=tool_name or "",
                    arguments=arguments,
                    agent_id=agent_id,
                    agent_config=agent_config
                )
                
                tool_executions.append({
                    "tool_name": tool_name,
                    "arguments": arguments,
                    "result": result
                })
                
                # Add tool result to conversation
                tool_results.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name or "unknown",
                    "content": json.dumps(result)
                })
                tool_call_entries.append({
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_name or "",
                        "arguments": json.dumps(arguments)
                        if not isinstance(arguments, str)
                        else arguments
                    }
                })
            
            # Add assistant message with tool calls
            conversation_messages.append({
                "role": "assistant",
                "content": message.content if hasattr(message, 'content') and message.content else "",
                "tool_calls": tool_call_entries
            })
            
            # Add tool results
            conversation_messages.extend(tool_results)
        
        # Max iterations reached
        return {
            "content": "Maximum tool execution iterations reached",
            "tool_executions": tool_executions,
            "iterations": iterations,
            "finish_reason": "max_iterations"
        }


# Global LLM client instance
llm_client = LLMClient()
