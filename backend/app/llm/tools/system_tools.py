"""System information and utility tools."""
import os
import platform
import time
from typing import Any, Dict, Optional
from .base import BaseTool, BaseToolset


class GetSystemInfoTool(BaseTool):
    """Get system information."""
    
    def __init__(self):
        super().__init__()
        self.name = "get_system_info"
        self.description = "Get information about the system"
        self.parameters = {
            "type": "object",
            "properties": {},
            "required": []
        }
        self.security_level = "safe"
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute get system info."""
        return {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "platform_release": platform.release(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "hostname": platform.node()
        }


class GetEnvironmentVarTool(BaseTool):
    """Get environment variable."""
    
    def __init__(self):
        super().__init__()
        self.name = "get_environment_var"
        self.description = "Get an environment variable value"
        self.parameters = {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Environment variable name"
                },
                "default": {
                    "type": "string",
                    "description": "Default value if not found"
                }
            },
            "required": ["name"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate environment variable access."""
        var_name = arguments.get("name", "")
        
        # Block sensitive environment variables
        blocked_vars = [
            "PASSWORD", "SECRET", "KEY", "TOKEN", 
            "API_KEY", "PRIVATE", "CREDENTIALS"
        ]
        
        for blocked in blocked_vars:
            if blocked in var_name.upper():
                return False, f"Access to sensitive environment variable '{var_name}' is restricted"
        
        return True, None
    
    async def execute(
        self,
        name: str,
        default: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute get environment variable."""
        value = os.environ.get(name, default)
        
        return {
            "name": name,
            "value": value,
            "found": name in os.environ
        }


class CalculateMathTool(BaseTool):
    """Calculate mathematical expressions."""
    
    def __init__(self):
        super().__init__()
        self.name = "calculate_math"
        self.description = "Evaluate a mathematical expression"
        self.parameters = {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate (e.g., '2 + 2', 'sqrt(16)')"
                }
            },
            "required": ["expression"]
        }
        self.security_level = "safe"
    
    async def execute(self, expression: str, **kwargs) -> Dict[str, Any]:
        """Execute math calculation."""
        try:
            # Use a safe eval with limited builtins
            import math
            
            # Allowed functions
            safe_dict = {
                "abs": abs,
                "round": round,
                "min": min,
                "max": max,
                "sum": sum,
                "sqrt": math.sqrt,
                "pow": pow,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "pi": math.pi,
                "e": math.e,
                "log": math.log,
                "exp": math.exp,
                "floor": math.floor,
                "ceil": math.ceil
            }
            
            # Evaluate expression
            result = eval(expression, {"__builtins__": {}}, safe_dict)
            
            return {
                "success": True,
                "expression": expression,
                "result": result,
                "result_type": type(result).__name__
            }
        except Exception as e:
            return {
                "success": False,
                "expression": expression,
                "error": str(e)
            }


class SystemToolset(BaseToolset):
    """Toolset for system operations."""
    
    def __init__(self):
        super().__init__()
        self.name = "system_tools"
        self.description = "Tools for system information and utilities"
        self.tools = [
            GetSystemInfoTool(),
            GetEnvironmentVarTool(),
            CalculateMathTool()
        ]

