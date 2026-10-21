"""MCP composition root - services are created and tools registered here (R-PY-05).

Run with `python -m app.mcp_server` (stdio transport). Tests call `build_server(...)`
with their own settings and session factory; there is no module-level server.
"""

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

from app import __version__
from app.config import Settings, load_settings
from app.features.health.service import HealthService
from app.features.health.tools import create_health_tools
from app.lib.database import SessionFactory, build_engine, build_session_factory
from app.lib.mcp import McpToolResult


def _to_call_result(result: McpToolResult) -> CallToolResult:
    """Translate the feature envelope into the SDK result type."""
    return CallToolResult(
        content=[TextContent(type="text", text=block.text) for block in result.content],
        is_error=result.is_error,
    )


def build_server(
    settings: Settings | None = None,
    session_factory: SessionFactory | None = None,
) -> MCPServer:
    """Build the MCP server; every argument is an override for tests."""
    settings = settings or load_settings()
    if session_factory is None:
        engine = build_engine(settings.database_url, echo=settings.database_echo)
        session_factory = build_session_factory(engine)

    server = MCPServer(name=settings.app_name, version=__version__)

    health_service = HealthService(
        version=__version__, environment=settings.environment, session_factory=session_factory
    )
    health_tools = create_health_tools(health_service)

    @server.tool(name="health_check", description="Service health, including the database.")
    async def health_check() -> CallToolResult:
        return _to_call_result(await health_tools.health_check())

    return server


def main() -> None:
    """Entry point: `python -m app.mcp_server`."""
    build_server().run(transport="stdio")


if __name__ == "__main__":
    main()
