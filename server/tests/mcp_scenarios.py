"""Subprocess fixture: inject failures through the real MCP composition root."""

import sys

from app.features.health.schema import HealthResponse
from app.features.health.service import HealthService
from app.lib.errors import AppError
from app.mcp_server import build_server


class ErrorHealth(HealthService):
    async def check(self) -> HealthResponse:
        raise AppError.not_found("Dependency not found", code="DEPENDENCY_MISSING")


class InvalidHealth(HealthService):
    async def check(self) -> HealthResponse:
        result = await super().check()
        return result.model_copy(update={"status": "not-a-health-status"})


if __name__ == "__main__":
    cls = ErrorHealth if sys.argv[1] == "error" else InvalidHealth
    build_server(health_service=cls(version="0.1.0", environment="test")).run(transport="stdio")
