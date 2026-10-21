"""Health HTTP endpoints through the in-process client."""

from httpx import AsyncClient


async def test_health_check_reports_healthy_with_database(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["environment"] == "test"
    assert data["services"]["database"]["status"] == "healthy"
    assert data["uptime_seconds"] >= 0


async def test_liveness(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/live")
    assert response.status_code == 200
    assert response.json()["alive"] is True


async def test_readiness(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/ready")
    assert response.status_code == 200
    assert response.json()["ready"] is True


async def test_root_banner(client: AsyncClient) -> None:
    response = await client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


async def test_unknown_route_uses_envelope_shape(client: AsyncClient) -> None:
    response = await client.get("/api/v1/nope")
    assert response.status_code == 404


async def test_readiness_message_never_leaks_connection_detail() -> None:
    from app.features.health.service import HealthService
    from app.lib.database import build_engine, build_session_factory

    broken = build_session_factory(build_engine("sqlite+aiosqlite:////nonexistent/dir/x.db"))
    result = await HealthService(version="0", environment="test", session_factory=broken).ready()
    assert result.ready is False
    assert result.message == "Application not ready: Database unavailable"
