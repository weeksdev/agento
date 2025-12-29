"""File system operation tools."""
import os
import shutil
from pathlib import Path
from typing import Any, Dict, Optional
from .base import BaseTool, BaseToolset
from .tool_security import security_manager


class ReadFileTool(BaseTool):
    """Read file contents."""
    
    def __init__(self):
        super().__init__()
        self.name = "read_file"
        self.description = "Read the contents of a file"
        self.parameters = {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the file to read"
                },
                "encoding": {
                    "type": "string",
                    "description": "File encoding (default: utf-8)",
                    "default": "utf-8"
                }
            },
            "required": ["path"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate file read permissions."""
        path = arguments.get("path")
        if not path:
            return False, "Path is required"
        
        return security_manager.validate_filesystem_path(
            path, agent_config, operation="read"
        )
    
    async def execute(self, path: str, encoding: str = "utf-8", **kwargs) -> Dict[str, Any]:
        """Execute file read."""
        try:
            with open(path, 'r', encoding=encoding) as f:
                content = f.read()
            
            file_size = os.path.getsize(path)
            
            return {
                "content": content,
                "size_bytes": file_size,
                "path": path,
                "success": True
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": f"File not found: {path}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class WriteFileTool(BaseTool):
    """Write content to a file."""
    
    def __init__(self):
        super().__init__()
        self.name = "write_file"
        self.description = "Write content to a file (creates or overwrites)"
        self.parameters = {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the file to write"
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to the file"
                },
                "encoding": {
                    "type": "string",
                    "description": "File encoding (default: utf-8)",
                    "default": "utf-8"
                }
            },
            "required": ["path", "content"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate file write permissions."""
        path = arguments.get("path")
        if not path:
            return False, "Path is required"
        
        return security_manager.validate_filesystem_path(
            path, agent_config, operation="write"
        )
    
    async def execute(
        self,
        path: str,
        content: str,
        encoding: str = "utf-8",
        **kwargs
    ) -> Dict[str, Any]:
        """Execute file write."""
        try:
            # Create parent directories if they don't exist
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(path, 'w', encoding=encoding) as f:
                f.write(content)
            
            return {
                "success": True,
                "path": path,
                "bytes_written": len(content.encode(encoding))
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class ListDirectoryTool(BaseTool):
    """List directory contents."""
    
    def __init__(self):
        super().__init__()
        self.name = "list_directory"
        self.description = "List files and folders in a directory"
        self.parameters = {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the directory to list"
                },
                "include_hidden": {
                    "type": "boolean",
                    "description": "Include hidden files (starting with .)",
                    "default": False
                }
            },
            "required": ["path"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate directory read permissions."""
        path = arguments.get("path")
        if not path:
            return False, "Path is required"
        
        return security_manager.validate_filesystem_path(
            path, agent_config, operation="read"
        )
    
    async def execute(
        self,
        path: str,
        include_hidden: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute directory listing."""
        try:
            entries = []
            for entry in os.listdir(path):
                if not include_hidden and entry.startswith('.'):
                    continue
                
                entry_path = os.path.join(path, entry)
                stat = os.stat(entry_path)
                
                entries.append({
                    "name": entry,
                    "type": "directory" if os.path.isdir(entry_path) else "file",
                    "size": stat.st_size,
                    "modified": stat.st_mtime
                })
            
            return {
                "success": True,
                "path": path,
                "entries": entries,
                "count": len(entries)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class CreateDirectoryTool(BaseTool):
    """Create a new directory."""
    
    def __init__(self):
        super().__init__()
        self.name = "create_directory"
        self.description = "Create a new directory (including parent directories)"
        self.parameters = {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the directory to create"
                }
            },
            "required": ["path"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate directory creation permissions."""
        path = arguments.get("path")
        if not path:
            return False, "Path is required"
        
        return security_manager.validate_filesystem_path(
            path, agent_config, operation="write"
        )
    
    async def execute(self, path: str, **kwargs) -> Dict[str, Any]:
        """Execute directory creation."""
        try:
            Path(path).mkdir(parents=True, exist_ok=True)
            
            return {
                "success": True,
                "path": path,
                "message": "Directory created successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class DeleteFileTool(BaseTool):
    """Delete a file."""
    
    def __init__(self):
        super().__init__()
        self.name = "delete_file"
        self.description = "Delete a file (requires approval)"
        self.parameters = {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the file to delete"
                }
            },
            "required": ["path"]
        }
        self.security_level = "dangerous"
        self.requires_approval = True
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate file deletion permissions."""
        path = arguments.get("path")
        if not path:
            return False, "Path is required"
        
        return security_manager.validate_filesystem_path(
            path, agent_config, operation="delete"
        )
    
    async def execute(self, path: str, **kwargs) -> Dict[str, Any]:
        """Execute file deletion."""
        try:
            os.remove(path)
            
            return {
                "success": True,
                "path": path,
                "message": "File deleted successfully"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": f"File not found: {path}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class MoveFileTool(BaseTool):
    """Move or rename a file."""
    
    def __init__(self):
        super().__init__()
        self.name = "move_file"
        self.description = "Move or rename a file"
        self.parameters = {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "description": "Source file path"
                },
                "destination": {
                    "type": "string",
                    "description": "Destination file path"
                }
            },
            "required": ["source", "destination"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate file move permissions."""
        source = arguments.get("source")
        destination = arguments.get("destination")
        
        if not source or not destination:
            return False, "Source and destination are required"
        
        # Check both paths
        is_valid, error = security_manager.validate_filesystem_path(
            source, agent_config, operation="write"
        )
        if not is_valid:
            return False, f"Source: {error}"
        
        is_valid, error = security_manager.validate_filesystem_path(
            destination, agent_config, operation="write"
        )
        if not is_valid:
            return False, f"Destination: {error}"
        
        return True, None
    
    async def execute(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Execute file move."""
        try:
            shutil.move(source, destination)
            
            return {
                "success": True,
                "source": source,
                "destination": destination,
                "message": "File moved successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class GetFileInfoTool(BaseTool):
    """Get file metadata."""
    
    def __init__(self):
        super().__init__()
        self.name = "get_file_info"
        self.description = "Get metadata about a file"
        self.parameters = {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the file"
                }
            },
            "required": ["path"]
        }
        self.security_level = "restricted"
    
    def validate_permissions(
        self,
        agent_config: Dict[str, Any],
        arguments: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """Validate file info permissions."""
        path = arguments.get("path")
        if not path:
            return False, "Path is required"
        
        return security_manager.validate_filesystem_path(
            path, agent_config, operation="read"
        )
    
    async def execute(self, path: str, **kwargs) -> Dict[str, Any]:
        """Execute get file info."""
        try:
            stat = os.stat(path)
            
            return {
                "success": True,
                "path": path,
                "size_bytes": stat.st_size,
                "created": stat.st_ctime,
                "modified": stat.st_mtime,
                "is_file": os.path.isfile(path),
                "is_directory": os.path.isdir(path),
                "extension": Path(path).suffix
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class FilesystemToolset(BaseToolset):
    """Toolset for file system operations."""
    
    def __init__(self):
        super().__init__()
        self.name = "filesystem_tools"
        self.description = "Tools for file system operations"
        self.tools = [
            ReadFileTool(),
            WriteFileTool(),
            ListDirectoryTool(),
            CreateDirectoryTool(),
            DeleteFileTool(),
            MoveFileTool(),
            GetFileInfoTool()
        ]

