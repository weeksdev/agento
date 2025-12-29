"""Security manager for tool execution."""
import time
from typing import Dict, Any, Optional, List
from uuid import UUID
from pathlib import Path


class ToolSecurityManager:
    """Manages security and permissions for tool execution."""
    
    def __init__(self):
        """Initialize security manager."""
        # Rate limiting: {agent_id: {toolset: [(timestamp, count)]}}
        self._rate_limits: Dict[UUID, Dict[str, List[tuple[float, int]]]] = {}
    
    def validate_toolset_enabled(
        self,
        toolset_name: str,
        agent_config: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """
        Check if a toolset is enabled for an agent.
        
        Args:
            toolset_name: Name of the toolset
            agent_config: Agent configuration
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        enabled_toolsets = agent_config.get("enabled_toolsets", [])
        
        if toolset_name not in enabled_toolsets:
            return False, f"Toolset '{toolset_name}' is not enabled for this agent"
        
        return True, None
    
    def validate_filesystem_path(
        self,
        path: str,
        agent_config: Dict[str, Any],
        operation: str = "read"
    ) -> tuple[bool, Optional[str]]:
        """
        Validate filesystem path access.
        
        Args:
            path: File system path to validate
            agent_config: Agent configuration
            operation: Operation type (read, write, delete)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        fs_config = agent_config.get("tool_permissions", {}).get("filesystem_tools", {})
        allowed_paths = fs_config.get("allowed_paths", [])
        
        if not allowed_paths:
            return False, "No filesystem paths are allowed for this agent"
        
        # Resolve to absolute path
        abs_path = Path(path).resolve()
        
        # Check if path is within allowed paths
        is_allowed = False
        for allowed_path in allowed_paths:
            allowed_abs = Path(allowed_path).resolve()
            try:
                abs_path.relative_to(allowed_abs)
                is_allowed = True
                break
            except ValueError:
                continue
        
        if not is_allowed:
            return False, f"Path '{path}' is not in allowed paths: {allowed_paths}"
        
        # Check operation-specific permissions
        if operation == "write" and not fs_config.get("can_write", False):
            return False, "Write operations are not allowed"
        
        if operation == "delete" and not fs_config.get("can_delete", False):
            return False, "Delete operations are not allowed"
        
        return True, None
    
    def validate_web_domain(
        self,
        url: str,
        agent_config: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """
        Validate web domain access.
        
        Args:
            url: URL to validate
            agent_config: Agent configuration
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        from urllib.parse import urlparse
        
        web_config = agent_config.get("tool_permissions", {}).get("web_tools", {})
        allowed_domains = web_config.get("allowed_domains", [])
        
        if not allowed_domains:
            return False, "No web domains are allowed for this agent"
        
        # Allow all domains if * is in allowed list
        if "*" in allowed_domains:
            return True, None
        
        # Parse URL and check domain
        parsed = urlparse(url)
        domain = parsed.netloc
        
        # Check exact match or wildcard match
        for allowed in allowed_domains:
            if allowed.startswith("*."):
                # Wildcard subdomain match
                if domain.endswith(allowed[2:]):
                    return True, None
            elif domain == allowed:
                return True, None
        
        return False, f"Domain '{domain}' is not in allowed domains: {allowed_domains}"
    
    def check_rate_limit(
        self,
        agent_id: UUID,
        toolset_name: str,
        agent_config: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """
        Check if agent has exceeded rate limits.
        
        Args:
            agent_id: Agent ID
            toolset_name: Toolset name
            agent_config: Agent configuration
            
        Returns:
            Tuple of (is_allowed, error_message)
        """
        toolset_config = agent_config.get("tool_permissions", {}).get(toolset_name, {})
        max_per_minute = toolset_config.get("max_requests_per_minute")
        
        if not max_per_minute:
            # No rate limit configured
            return True, None
        
        current_time = time.time()
        one_minute_ago = current_time - 60
        
        # Initialize tracking for this agent
        if agent_id not in self._rate_limits:
            self._rate_limits[agent_id] = {}
        
        if toolset_name not in self._rate_limits[agent_id]:
            self._rate_limits[agent_id][toolset_name] = []
        
        # Clean old entries
        self._rate_limits[agent_id][toolset_name] = [
            (ts, count) for ts, count in self._rate_limits[agent_id][toolset_name]
            if ts > one_minute_ago
        ]
        
        # Count requests in last minute
        total_requests = sum(
            count for _, count in self._rate_limits[agent_id][toolset_name]
        )
        
        if total_requests >= max_per_minute:
            return False, f"Rate limit exceeded: {max_per_minute} requests per minute"
        
        # Add current request
        self._rate_limits[agent_id][toolset_name].append((current_time, 1))
        
        return True, None
    
    def validate_tool_arguments(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        agent_config: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """
        Validate tool arguments.
        
        Args:
            tool_name: Tool name
            arguments: Tool arguments
            agent_config: Agent configuration
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Add tool-specific validation here
        # For now, basic validation
        
        if not isinstance(arguments, dict):
            return False, "Arguments must be a dictionary"
        
        return True, None
    
    def requires_approval(
        self,
        tool_name: str,
        agent_config: Dict[str, Any]
    ) -> bool:
        """
        Check if tool requires approval before execution.
        
        Args:
            tool_name: Tool name
            agent_config: Agent configuration
            
        Returns:
            True if approval required
        """
        requires_approval_list = agent_config.get("requires_approval", [])
        return tool_name in requires_approval_list


# Global security manager instance
security_manager = ToolSecurityManager()

