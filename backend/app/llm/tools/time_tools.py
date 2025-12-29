"""Time and date related tools."""
from datetime import datetime, timedelta
from typing import Any, Dict, Optional
from .base import BaseTool, BaseToolset


class GetCurrentTimeTool(BaseTool):
    """Get current time and date."""
    
    def __init__(self):
        super().__init__()
        self.name = "get_current_time"
        self.description = "Get the current date and time in ISO format"
        self.parameters = {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string",
                    "description": "Timezone (optional, defaults to UTC)",
                    "default": "UTC"
                }
            },
            "required": []
        }
        self.security_level = "safe"
    
    async def execute(self, timezone: str = "UTC", **kwargs) -> Dict[str, Any]:
        """Execute get current time."""
        now = datetime.utcnow()
        return {
            "timestamp": now.isoformat(),
            "unix_timestamp": int(now.timestamp()),
            "timezone": timezone,
            "human_readable": now.strftime("%Y-%m-%d %H:%M:%S")
        }


class CalculateDateTool(BaseTool):
    """Calculate date by adding/subtracting time."""
    
    def __init__(self):
        super().__init__()
        self.name = "calculate_date"
        self.description = "Calculate a date by adding or subtracting time from a starting date"
        self.parameters = {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": "Starting date in ISO format (defaults to now)"
                },
                "days": {
                    "type": "integer",
                    "description": "Number of days to add (negative to subtract)",
                    "default": 0
                },
                "weeks": {
                    "type": "integer",
                    "description": "Number of weeks to add (negative to subtract)",
                    "default": 0
                },
                "hours": {
                    "type": "integer",
                    "description": "Number of hours to add (negative to subtract)",
                    "default": 0
                }
            },
            "required": []
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        start_date: Optional[str] = None,
        days: int = 0,
        weeks: int = 0,
        hours: int = 0,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute date calculation."""
        if start_date:
            base_date = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        else:
            base_date = datetime.utcnow()
        
        delta = timedelta(days=days, weeks=weeks, hours=hours)
        result_date = base_date + delta
        
        return {
            "result_date": result_date.isoformat(),
            "human_readable": result_date.strftime("%Y-%m-%d %H:%M:%S"),
            "days_changed": days + (weeks * 7)
        }


class FormatDateTool(BaseTool):
    """Format date to different formats."""
    
    def __init__(self):
        super().__init__()
        self.name = "format_date"
        self.description = "Format a date to a specific format"
        self.parameters = {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date to format in ISO format"
                },
                "format": {
                    "type": "string",
                    "description": "Format string (e.g., '%Y-%m-%d', '%B %d, %Y')",
                    "default": "%Y-%m-%d"
                }
            },
            "required": ["date"]
        }
        self.security_level = "safe"
    
    async def execute(self, date: str, format: str = "%Y-%m-%d", **kwargs) -> Dict[str, Any]:
        """Execute date formatting."""
        date_obj = datetime.fromisoformat(date.replace('Z', '+00:00'))
        formatted = date_obj.strftime(format)
        
        return {
            "formatted_date": formatted,
            "original_date": date,
            "format_used": format
        }


class ParseDateTool(BaseTool):
    """Parse date string to ISO format."""
    
    def __init__(self):
        super().__init__()
        self.name = "parse_date"
        self.description = "Parse a date string to ISO format"
        self.parameters = {
            "type": "object",
            "properties": {
                "date_string": {
                    "type": "string",
                    "description": "Date string to parse (e.g., '2024-01-15', 'January 15, 2024')"
                },
                "format": {
                    "type": "string",
                    "description": "Format string if known (e.g., '%Y-%m-%d')"
                }
            },
            "required": ["date_string"]
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        date_string: str,
        format: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute date parsing."""
        from dateutil import parser
        
        try:
            if format:
                date_obj = datetime.strptime(date_string, format)
            else:
                # Use dateutil parser for flexible parsing
                date_obj = parser.parse(date_string)
            
            return {
                "iso_format": date_obj.isoformat(),
                "unix_timestamp": int(date_obj.timestamp()),
                "human_readable": date_obj.strftime("%Y-%m-%d %H:%M:%S"),
                "parsed_successfully": True
            }
        except Exception as e:
            return {
                "parsed_successfully": False,
                "error": str(e),
                "input": date_string
            }


class TimeToolset(BaseToolset):
    """Toolset for time and date operations."""
    
    def __init__(self):
        super().__init__()
        self.name = "time_tools"
        self.description = "Tools for working with dates and times"
        self.tools = [
            GetCurrentTimeTool(),
            CalculateDateTool(),
            FormatDateTool(),
            ParseDateTool()
        ]

