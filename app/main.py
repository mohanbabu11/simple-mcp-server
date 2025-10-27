from typing import Any, Dict, Optional

from fastapi import Body, FastAPI, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.mcp_server import MCPServer


app = FastAPI(
    title="Simple MCP Server",
    description="Production-ready MCP server with Docker deployment",
    version="0.1.0"
)

mcp_server: Optional[MCPServer] = None

def _get_mcp_server() -> MCPServer:
    print("_get_mcp_server called")
    if not mcp_server:
        raise HTTPException(status_code=503, detail="MCP server not initialized")
    return mcp_server


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str

@app.on_event("startup")
async def startup_event() -> None:
    print("Starting main of Simple MCP Server...")
    global mcp_server
    mcp_server = MCPServer()

@app.on_event("shutdown")
async def shutdown_event() -> None:
    print("Shutting down Simple MCP Server...")
    global mcp_server
    if mcp_server:
        await mcp_server.stop()
        mcp_server = None

def _tool_to_dict(tool: Any) -> Dict[str, Any]:
    """Serialize MCP Tool objects without assuming Pydantic version"""
    print("Serializing tool:", tool)
    if hasattr(tool, "model_dump"):
        return tool.model_dump()
    if hasattr(tool, "dict"):
        return tool.dict()
    return {
        "name": getattr(tool, "name", "unknown"),
        "description": getattr(tool, "description", ""),
        "inputSchema": getattr(tool, "inputSchema", {}),
    }

@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service=settings.service_name,
        environment=settings.environment
    )

@app.get("/")
async def root() -> Dict[str, str]:
    return {
        "message": "Simple MCP Server",
        "version": "0.1.0",
        "docs": "/docs",
        "mcp_tools": "/mcp/tools"
    }


@app.get("/mcp/tools")
async def list_mcp_tools() -> Dict[str, Any]:
    server = _get_mcp_server()
    tools = server.get_tool_definitions()
    return {"tools": [_tool_to_dict(tool) for tool in tools]}


