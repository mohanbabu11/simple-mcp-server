import asyncio
import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional

from mcp.server import Server
from mcp.types import Tool, TextContent

class MCPServer:

    def __init__(self):
        # This is the Server Name
        print("Starting Simple MCP Server...")
        self.server = Server("mcp-server")
        #step below is to used calling handling, configuring what handles what tools etc.,
        self._register_handlers()


    def _register_handlers(self):

        print("Registering MCP Tool handlers...")
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            print("Registering list_tools handler...")
            return self.get_tool_definitions()

        @self.server.call_tool()
        
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            print("Registering call_tool handler...")
            try:
                result = await self.execute_tool(name, arguments)
                serialized = json.dumps(result, default=str)
                return [TextContent(type="text", text=serialized)]
            except Exception as e:
                return [TextContent(type="text", text=f"Error: {str(e)}")]

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:

        print("execute_tool called with:", name, arguments)
        tool_name = name.lower()
        if tool_name == "calculate":
            self._require_arguments(arguments, ("operation", "a", "b"))
            return await self._calculate(
                arguments["operation"],
                arguments["a"],
                arguments["b"]
            )

        raise ValueError(f"Unknown tool: {name}")

    async def _calculate(self, operation: str, a: float, b: float) -> Dict[str, Any]:
        """Perform arithmetic calculation"""
        operations = {
            "add": lambda x, y: x + y,
            "subtract": lambda x, y: x - y,
            "multiply": lambda x, y: x * y,
            "divide": lambda x, y: x / y if y != 0 else "Error: Division by zero"
        }

        result = operations[operation](a, b)
        return {
            "operation": operation,
            "a": a,
            "b": b,
            "result": result
        }
        
    def get_tool_definitions(self) -> List[Tool]:
        print("Getting tool definitions...")
        return [
            Tool(
                name="calculate",
                description="Perform basic arithmetic calculations (add, subtract, multiply, divide)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "operation": {
                            "type": "string",
                            "enum": ["add", "subtract", "multiply", "divide"],
                            "description": "The arithmetic operation to perform"
                        },
                        "a": {
                            "type": "number",
                            "description": "First number"
                        },
                        "b": {
                            "type": "number",
                            "description": "Second number"
                        }
                    },
                    "required": ["operation", "a", "b"]
                }
            )]

async def main():
    """Main entry point for MCP server"""
    mcp_server = MCPServer()

    try:

        await mcp_server.start()
        print("MCP Server is running. Press Ctrl+C to stop.")

        # Run MCP server via stdio -connect from claude destop use stdio.
        from mcp.server.stdio import stdio_server
        async with stdio_server() as (read_stream, write_stream):
            await mcp_server.server.run(
                read_stream,
                write_stream,
                mcp_server.server.create_initialization_options()
            )
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        await mcp_server.stop()

if __name__ == "__main__":
    print("MCP main server call")
    asyncio.run(main())
        
