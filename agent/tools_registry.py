"""Tool registry for managing available cybersecurity tools."""

import json
import inspect
from typing import Any, Optional


class ToolRegistry:
    """Manages tool registration and execution for the agent."""

    def __init__(self):
        self._tools: dict[str, dict] = {}

    def register(self, name: str, description: str, parameters: dict, func, category: str = "general"):
        self._tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters,
            "func": func,
            "category": category,
        }

    def get_openai_tools(self, tool_names: Optional[list[str]] = None) -> list[dict]:
        """Return tools in OpenAI function-calling format."""
        tools = []
        names = tool_names or list(self._tools.keys())
        for name in names:
            if name not in self._tools:
                continue
            t = self._tools[name]
            tools.append({
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t["description"],
                    "parameters": t["parameters"],
                }
            })
        return tools

    def get_tools_description(self, tool_names: Optional[list[str]] = None) -> str:
        names = tool_names or list(self._tools.keys())
        lines = []
        for name in names:
            if name not in self._tools:
                continue
            t = self._tools[name]
            lines.append(f"- **{t['name']}** ({t['category']}): {t['description']}")
        return "\n".join(lines) if lines else "No tools available."

    def list_tools(self) -> list[dict]:
        return [
            {"name": t["name"], "description": t["description"], "category": t["category"]}
            for t in self._tools.values()
        ]

    def execute(self, tool_name: str, arguments: dict) -> str:
        if tool_name not in self._tools:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})
        try:
            result = self._tools[tool_name]["func"](**arguments)
            return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})

    async def execute_async(self, tool_name: str, arguments: dict) -> str:
        if tool_name not in self._tools:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})
        try:
            func = self._tools[tool_name]["func"]
            if inspect.iscoroutinefunction(func):
                result = await func(**arguments)
            else:
                result = func(**arguments)
            return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})

    def get_all_tool_names(self) -> list[str]:
        return list(self._tools.keys())

    def get_tool(self, name: str) -> Optional[dict]:
        return self._tools.get(name)


# Global registry instance
tool_registry = ToolRegistry()
