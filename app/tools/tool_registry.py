from typing import Dict, Any, List, Callable
import json

from app.tools.class_tools import (
    get_class_schedule,
    get_class_availability,
    register_to_class,
)
from app.tools.business_tools import (
    get_business_faq,
    get_location,
)


class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, Callable] = {
            "get_class_schedule": get_class_schedule,
            "get_class_availability": get_class_availability,
            "register_to_class": register_to_class,
            "get_business_faq": get_business_faq,
            "get_location": get_location,
        }

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_class_schedule",
                    "description": "Get the schedule for a specific class or all classes",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "class_name": {
                                "type": "string",
                                "description": "Name of the class to get schedule for. If not provided, returns all classes.",
                            },
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_class_availability",
                    "description": "Check availability and enrollment status for a class",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "class_name": {
                                "type": "string",
                                "description": "Name of the class to check availability for",
                            },
                        },
                        "required": ["class_name"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "register_to_class",
                    "description": "Register a user to a class",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "class_name": {
                                "type": "string",
                                "description": "Name of the class to register for",
                            },
                        },
                        "required": ["class_name"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_business_faq",
                    "description": "Get frequently asked questions and answers about the business",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {
                                "type": "string",
                                "description": "The question to search for in the FAQ",
                            },
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_location",
                    "description": "Get the business location and address information",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                    },
                },
            },
        ]

    async def execute_tool(self, tool_name: str, arguments: str) -> Any:
        if tool_name not in self.tools:
            return f"Tool {tool_name} not found"
        
        try:
            args = json.loads(arguments) if isinstance(arguments, str) else arguments
            tool_func = self.tools[tool_name]
            return await tool_func(**args)
        except Exception as e:
            return f"Error executing tool {tool_name}: {str(e)}"

