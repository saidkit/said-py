"""Health MCP tool - asserts the ok() envelope the mcp Checker's recompute relies on."""

from app.features.health.service import HealthService
from app.features.health.tools import create_health_tools
from app.lib.database import SessionFactory
from app.lib.errors import AppError
from app.lib.mcp import err, ok


async def test_health_check_returns_ok_envelope(session_factory: SessionFactory) -> None:
    tools = create_health_tools(
        HealthService(version="0.0.0", environment="test", session_factory=session_factory)
    )
    result = await tools.health_check()
    assert result.is_error is False
    assert result.content[0].type == "text"
    payload = result.payload()
    assert payload["status"] == "healthy"
    assert payload["services"]["database"]["status"] == "healthy"


async def test_health_check_without_database_is_healthy() -> None:
    tools = create_health_tools(HealthService(version="0.0.0", environment="test"))
    payload = (await tools.health_check()).payload()
    assert payload["status"] == "healthy"
    assert payload["services"] == {}


def test_envelope_helpers() -> None:
    assert ok({"a": 1}).payload() == {"a": 1}
    failure = err(AppError.not_found("gone", code="GONE"))
    assert failure.is_error is True
    assert failure.payload() == {"error": "gone", "code": "GONE", "status_code": 404}
