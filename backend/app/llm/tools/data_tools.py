"""Data processing and parsing tools."""
import json
import csv
from io import StringIO
from typing import Any, Dict, Optional
from .base import BaseTool, BaseToolset


class ParseJsonTool(BaseTool):
    """Parse JSON data."""
    
    def __init__(self):
        super().__init__()
        self.name = "parse_json"
        self.description = "Parse JSON string into structured data"
        self.parameters = {
            "type": "object",
            "properties": {
                "json_string": {
                    "type": "string",
                    "description": "JSON string to parse"
                }
            },
            "required": ["json_string"]
        }
        self.security_level = "safe"
    
    async def execute(self, json_string: str, **kwargs) -> Dict[str, Any]:
        """Execute JSON parsing."""
        try:
            data = json.loads(json_string)
            
            return {
                "success": True,
                "data": data,
                "data_type": type(data).__name__
            }
        except json.JSONDecodeError as e:
            return {
                "success": False,
                "error": f"Invalid JSON: {str(e)}"
            }


class ParseCsvTool(BaseTool):
    """Parse CSV data."""
    
    def __init__(self):
        super().__init__()
        self.name = "parse_csv"
        self.description = "Parse CSV string into structured data"
        self.parameters = {
            "type": "object",
            "properties": {
                "csv_string": {
                    "type": "string",
                    "description": "CSV string to parse"
                },
                "has_header": {
                    "type": "boolean",
                    "description": "Whether CSV has a header row (default: true)",
                    "default": True
                },
                "delimiter": {
                    "type": "string",
                    "description": "CSV delimiter (default: comma)",
                    "default": ","
                }
            },
            "required": ["csv_string"]
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        csv_string: str,
        has_header: bool = True,
        delimiter: str = ",",
        **kwargs
    ) -> Dict[str, Any]:
        """Execute CSV parsing."""
        try:
            reader = csv.reader(StringIO(csv_string), delimiter=delimiter)
            rows = list(reader)
            
            if not rows:
                return {
                    "success": True,
                    "data": [],
                    "row_count": 0
                }
            
            if has_header:
                headers = rows[0]
                data = [dict(zip(headers, row)) for row in rows[1:]]
                return {
                    "success": True,
                    "data": data,
                    "headers": headers,
                    "row_count": len(data)
                }
            else:
                return {
                    "success": True,
                    "data": rows,
                    "row_count": len(rows)
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class ConvertFormatTool(BaseTool):
    """Convert between different data formats."""
    
    def __init__(self):
        super().__init__()
        self.name = "convert_format"
        self.description = "Convert data between JSON, CSV, and other formats"
        self.parameters = {
            "type": "object",
            "properties": {
                "data": {
                    "type": "string",
                    "description": "Data to convert"
                },
                "from_format": {
                    "type": "string",
                    "description": "Source format",
                    "enum": ["json", "csv"]
                },
                "to_format": {
                    "type": "string",
                    "description": "Target format",
                    "enum": ["json", "csv"]
                }
            },
            "required": ["data", "from_format", "to_format"]
        }
        self.security_level = "safe"
    
    async def execute(
        self,
        data: str,
        from_format: str,
        to_format: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute format conversion."""
        try:
            # Parse source format
            if from_format == "json":
                parsed_data = json.loads(data)
            elif from_format == "csv":
                reader = csv.DictReader(StringIO(data))
                parsed_data = list(reader)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported source format: {from_format}"
                }
            
            # Convert to target format
            if to_format == "json":
                result = json.dumps(parsed_data, indent=2)
            elif to_format == "csv":
                if not parsed_data or not isinstance(parsed_data, list):
                    return {
                        "success": False,
                        "error": "CSV conversion requires list of dictionaries"
                    }
                
                output = StringIO()
                if isinstance(parsed_data[0], dict):
                    writer = csv.DictWriter(output, fieldnames=parsed_data[0].keys())
                    writer.writeheader()
                    writer.writerows(parsed_data)
                else:
                    writer = csv.writer(output)
                    writer.writerows(parsed_data)
                
                result = output.getvalue()
            else:
                return {
                    "success": False,
                    "error": f"Unsupported target format: {to_format}"
                }
            
            return {
                "success": True,
                "converted_data": result,
                "from_format": from_format,
                "to_format": to_format
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class ExtractTextTool(BaseTool):
    """Extract text from various data structures."""
    
    def __init__(self):
        super().__init__()
        self.name = "extract_text"
        self.description = "Extract plain text from structured data"
        self.parameters = {
            "type": "object",
            "properties": {
                "data": {
                    "type": "string",
                    "description": "Data to extract text from"
                },
                "format": {
                    "type": "string",
                    "description": "Data format",
                    "enum": ["json", "csv"],
                    "default": "json"
                }
            },
            "required": ["data"]
        }
        self.security_level = "safe"
    
    async def execute(self, data: str, format: str = "json", **kwargs) -> Dict[str, Any]:
        """Execute text extraction."""
        try:
            extracted_text = []
            
            if format == "json":
                parsed = json.loads(data)
                extracted_text = self._extract_text_recursive(parsed)
            elif format == "csv":
                reader = csv.reader(StringIO(data))
                for row in reader:
                    extracted_text.extend(row)
            
            return {
                "success": True,
                "text": " ".join(str(t) for t in extracted_text if t),
                "text_parts": extracted_text,
                "part_count": len(extracted_text)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _extract_text_recursive(self, obj) -> list:
        """Recursively extract text from nested structures."""
        result = []
        
        if isinstance(obj, dict):
            for value in obj.values():
                result.extend(self._extract_text_recursive(value))
        elif isinstance(obj, list):
            for item in obj:
                result.extend(self._extract_text_recursive(item))
        elif isinstance(obj, (str, int, float)):
            result.append(str(obj))
        
        return result


class DataToolset(BaseToolset):
    """Toolset for data processing operations."""
    
    def __init__(self):
        super().__init__()
        self.name = "data_tools"
        self.description = "Tools for parsing and processing data"
        self.tools = [
            ParseJsonTool(),
            ParseCsvTool(),
            ConvertFormatTool(),
            ExtractTextTool()
        ]

