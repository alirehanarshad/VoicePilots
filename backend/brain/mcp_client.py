"""
MCP Client — manages Model Context Protocol servers and tool execution.
"""
import asyncio
import json
import os
from typing import Dict, Any, List

class MCPClient:
    """
    Client for managing MCP servers and executing tools.
    For now, this implements a direct tool registry while allowing
    expansion to external MCP servers.
    """

    def __init__(self):
        self.tools = {}
        self._initialize_internal_tools()

    def _initialize_internal_tools(self):
        """Register built-in system tools."""
        try:
            from brain.mcp.tools.browser import (
                playwright_navigate, playwright_google_search, playwright_click, 
                playwright_fill, playwright_type, playwright_press, 
                playwright_screenshot, playwright_search_youtube,
                playwright_hover, playwright_select_option, playwright_evaluate,
                playwright_wait, playwright_scroll, playwright_get_text,
                playwright_get_attribute, playwright_wait_for_selector,
                playwright_reload, playwright_go_back, playwright_check,
                playwright_uncheck, playwright_drag_and_drop, playwright_focus,
                playwright_search_amazon
            )
            
            # --- Standard Playwright MCP Style Tools ---
            self.register_tool("playwright_navigate", playwright_navigate, "Navigate to a URL.", {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]})
            self.register_tool("playwright_google_search", playwright_google_search, "Search Google.", {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]})
            self.register_tool("playwright_click", playwright_click, "Click an element.", {"type": "object", "properties": {"selector": {"type": "string"}}, "required": ["selector"]})
            self.register_tool("playwright_fill", playwright_fill, "Fill an input field.", {"type": "object", "properties": {"selector": {"type": "string"}, "value": {"type": "string"}}, "required": ["selector", "value"]})
            self.register_tool("playwright_type", playwright_type, "Type text into an element.", {"type": "object", "properties": {"selector": {"type": "string"}, "text": {"type": "string"}}, "required": ["selector", "text"]})
            self.register_tool("playwright_press", playwright_press, "Press a keyboard key.", {"type": "object", "properties": {"key": {"type": "string"}}, "required": ["key"]})
            self.register_tool("playwright_hover", playwright_hover, "Hover over an element.", {"type": "object", "properties": {"selector": {"type": "string"}}, "required": ["selector"]})
            self.register_tool("playwright_select_option", playwright_select_option, "Select an option from a dropdown.", {"type": "object", "properties": {"selector": {"type": "string"}, "value": {"type": "string"}}, "required": ["selector", "value"]})
            self.register_tool("playwright_evaluate", playwright_evaluate, "Execute JavaScript on the page.", {"type": "object", "properties": {"script": {"type": "string"}}, "required": ["script"]})
            self.register_tool("playwright_wait", playwright_wait, "Wait for ms.", {"type": "object", "properties": {"ms": {"type": "integer"}}, "required": ["ms"]})
            self.register_tool("playwright_scroll", playwright_scroll, "Scroll the page.", {"type": "object", "properties": {"direction": {"type": "string", "enum": ["up", "down"]}, "amount": {"type": "integer"}}, "required": []})
            self.register_tool("playwright_get_text", playwright_get_text, "Get text content of an element.", {"type": "object", "properties": {"selector": {"type": "string"}}, "required": ["selector"]})
            self.register_tool("playwright_get_attribute", playwright_get_attribute, "Get attribute value of an element.", {"type": "object", "properties": {"selector": {"type": "string"}, "attribute": {"type": "string"}}, "required": ["selector", "attribute"]})
            self.register_tool("playwright_wait_for_selector", playwright_wait_for_selector, "Wait for an element to appear.", {"type": "object", "properties": {"selector": {"type": "string"}, "state": {"type": "string", "enum": ["visible", "hidden", "attached", "detached"]}}, "required": ["selector"]})
            self.register_tool("playwright_reload", playwright_reload, "Reload the page.", {"type": "object", "properties": {}, "required": []})
            self.register_tool("playwright_go_back", playwright_go_back, "Go back in history.", {"type": "object", "properties": {}, "required": []})
            self.register_tool("playwright_check", playwright_check, "Check a checkbox/radio.", {"type": "object", "properties": {"selector": {"type": "string"}}, "required": ["selector"]})
            self.register_tool("playwright_uncheck", playwright_uncheck, "Uncheck a checkbox.", {"type": "object", "properties": {"selector": {"type": "string"}}, "required": ["selector"]})
            self.register_tool("playwright_drag_and_drop", playwright_drag_and_drop, "Drag and drop.", {"type": "object", "properties": {"source": {"type": "string"}, "target": {"type": "string"}}, "required": ["source", "target"]})
            self.register_tool("playwright_focus", playwright_focus, "Focus an element.", {"type": "object", "properties": {"selector": {"type": "string"}}, "required": ["selector"]})
            self.register_tool("playwright_screenshot", playwright_screenshot, "Take a screenshot.", {"type": "object", "properties": {"path": {"type": "string"}}, "required": []})
            self.register_tool("playwright_search_youtube", playwright_search_youtube, "Search and play YouTube video.", {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]})
            self.register_tool("playwright_search_amazon", playwright_search_amazon, "Search Amazon and sort by cheapest.", {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]})

            # --- Legacy/Convenience Aliases ---
            from brain.mcp.tools.browser import google_search, search_youtube, amazon_search
            self.register_tool("google_search", google_search, "Search Google.", {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]})
            self.register_tool("search_youtube", search_youtube, "Search YouTube.", {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]})
            self.register_tool("amazon_search", amazon_search, "Search Amazon.", {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]})

        except ImportError:
            print("  [MCP] Browser tools not found, skipping registration.")


    def register_tool(self, name: str, handler, description: str, schema: dict):
        """Add a new tool to the registry."""
        self.tools[name] = {
            "handler": handler,
            "description": description,
            "schema": schema
        }

    async def execute(self, tool_name: str, arguments: Dict[str, Any] = None, session_id: str = "default") -> Any:
        """Call a registered tool."""
        if arguments is None:
            arguments = {}
            
        if tool_name not in self.tools:
            return {"error": f"Tool '{tool_name}' not found."}
        
        handler = self.tools[tool_name]["handler"]
        print(f"  [MCP] Executing: {tool_name} with args: {arguments} (Session: {session_id})")
        
        # Inject session_id if the handler accepts it
        import inspect
        sig = inspect.signature(handler)
        if "session_id" in sig.parameters:
            arguments["session_id"] = session_id
            
        try:
            return await handler(**arguments)
        except TypeError as te:
            return {"error": f"Argument mismatch for '{tool_name}': {str(te)}"}
        except Exception as e:
            return {"error": str(e)}

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Return tool metadata for the LLM."""
        return [
            {
                "name": name,
                "description": info["description"],
                "schema": info["schema"]
            }
            for name, info in self.tools.items()
        ]

mcp_client = MCPClient()
