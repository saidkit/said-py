"""MCP composition root - the tool list and the health_check envelope over MCPServer."""

import json

from app.config import Settings
from app.lib.database import SessionFactory
from app.mcp_server import build_server


async def test_server_lists_health_check(
    settings: Settings, session_factory: SessionFactory
) -> None:
    server = build_server(settings=settings, session_factory=session_factory)
    tools = await server.list_tools()
    assert [tool.name for tool in tools] == ["health_check"]
    assert tools[0].output_schema is not None
    assert "status" in tools[0].output_schema["properties"]
    assert "content" not in tools[0].output_schema["properties"]


async def test_health_check_tool_returns_ok_payload(
    settings: Settings, session_factory: SessionFactory
) -> None:
    server = build_server(settings=settings, session_factory=session_factory)
    result = await server.call_tool("health_check", {})
    assert result.is_error is False
    payload = json.loads(result.content[0].text)  # type: ignore[union-attr]
    assert payload["status"] == "healthy"
    assert payload["version"] == "0.1.0"
    assert result.structured_content == payload
