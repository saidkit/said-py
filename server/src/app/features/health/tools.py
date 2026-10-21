"""Health feature - MCP entry point (tools factory over the same service)."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from app.lib.errors import AppError
from app.lib.mcp import McpToolResult, err, ok

from .service import HealthService


@dataclass(frozen=True)
class HealthTools:
    """The tool callables this feature registers."""

    health_check: Callable[[], Awaitable[McpToolResult]]


def create_health_tools(service: HealthService) -> HealthTools:
    """Build the tools over an injected service; errors are returned, never raised."""

    async def health_check() -> McpToolResult:
        try:
            result = await service.check()
        except AppError as exc:
            return err(exc)
        return ok(result.model_dump(mode="json"))

    return HealthTools(health_check=health_check)
