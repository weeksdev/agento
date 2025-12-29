"""Web and HTTP related tools."""
import httpx
from typing import Any, Dict, Optional
from .base import BaseTool, BaseToolset
from .tool_security import security_manager


class SearchWebTool(BaseTool):
    """Search the web using DuckDuckGo."""
    
    def __init__(self):
        super().__init__()
        self.name = "search_web"
        self.description = "Search the web for information"
        self.parameters = {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of results to return (default: 5)",
                    "default": 5
                }
            },
            "required": ["query"]
        }
        self.security_level = "restricted"
    
    async def execute(self, query: str, num_results: int = 5, **kwargs) -> Dict[str, Any]:
        """Execute web search."""
        try:
            from duckduckgo_search import DDGS
            
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=num_results))
            
            return {
                "success": True,
                "query": query,
                "results": results,
                "count": len(results)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "query": query
            }


class FetchUrlTool(BaseTool):
    """Fetch content from a URL."""
    
    def __init__(self):
        super().__init__()
        self.name = "fetch_url"
        self.description = "Fetch content from a URL"
        self.parameters = {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "URL to fetch"
                },
                "method": {
                    "type": "string",
                    "description": "HTTP method (default: GET)",
                    "enum": ["GET", "POST"],
                    "default": "GET"
                }
            },
            "required": ["url"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate URL access permissions."""
        url = arguments.get("url")
        if not url:
            return False, "URL is required"
        
        return security_manager.validate_web_domain(url, agent_config)
    
    async def execute(self, url: str, method: str = "GET", **kwargs) -> Dict[str, Any]:
        """Execute URL fetch."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                if method == "GET":
                    response = await client.get(url)
                else:
                    response = await client.post(url)
                
                return {
                    "success": True,
                    "url": url,
                    "status_code": response.status_code,
                    "content": response.text,
                    "headers": dict(response.headers),
                    "content_length": len(response.content)
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "url": url
            }


class ApiRequestTool(BaseTool):
    """Make HTTP API requests."""
    
    def __init__(self):
        super().__init__()
        self.name = "api_request"
        self.description = "Make an HTTP API request"
        self.parameters = {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "API endpoint URL"
                },
                "method": {
                    "type": "string",
                    "description": "HTTP method",
                    "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"],
                    "default": "GET"
                },
                "headers": {
                    "type": "object",
                    "description": "HTTP headers (optional)"
                },
                "body": {
                    "type": "object",
                    "description": "Request body (for POST/PUT/PATCH)"
                }
            },
            "required": ["url"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate API request permissions."""
        url = arguments.get("url")
        if not url:
            return False, "URL is required"
        
        return security_manager.validate_web_domain(url, agent_config)
    
    async def execute(
        self,
        url: str,
        method: str = "GET",
        headers: Optional[Dict[str, str]] = None,
        body: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute API request."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                request_kwargs = {"url": url, "headers": headers or {}}
                
                if body and method in ["POST", "PUT", "PATCH"]:
                    request_kwargs["json"] = body
                
                response = await client.request(method, **request_kwargs)
                
                # Try to parse JSON response
                try:
                    response_data = response.json()
                except:
                    response_data = response.text
                
                return {
                    "success": True,
                    "url": url,
                    "method": method,
                    "status_code": response.status_code,
                    "data": response_data,
                    "headers": dict(response.headers)
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "url": url,
                "method": method
            }


class DownloadFileTool(BaseTool):
    """Download a file from a URL."""
    
    def __init__(self):
        super().__init__()
        self.name = "download_file"
        self.description = "Download a file from a URL to the filesystem"
        self.parameters = {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "URL of the file to download"
                },
                "destination": {
                    "type": "string",
                    "description": "Local path where file should be saved"
                }
            },
            "required": ["url", "destination"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate download permissions."""
        url = arguments.get("url")
        destination = arguments.get("destination")
        
        if not url or not destination:
            return False, "URL and destination are required"
        
        # Check URL access
        is_valid, error = security_manager.validate_web_domain(url, agent_config)
        if not is_valid:
            return False, f"URL: {error}"
        
        # Check filesystem write access
        is_valid, error = security_manager.validate_filesystem_path(
            destination, agent_config, operation="write"
        )
        if not is_valid:
            return False, f"Destination: {error}"
        
        return True, None
    
    async def execute(self, url: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Execute file download."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                
                # Write to file
                with open(destination, 'wb') as f:
                    f.write(response.content)
                
                return {
                    "success": True,
                    "url": url,
                    "destination": destination,
                    "size_bytes": len(response.content),
                    "content_type": response.headers.get('content-type')
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "url": url
            }


class WebToolset(BaseToolset):
    """Toolset for web and HTTP operations."""
    
    def __init__(self):
        super().__init__()
        self.name = "web_tools"
        self.description = "Tools for web scraping, API calls, and downloads"
        self.tools = [
            SearchWebTool(),
            FetchUrlTool(),
            ApiRequestTool(),
            DownloadFileTool()
        ]

