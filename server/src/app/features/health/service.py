"""Health service - shared by the HTTP router and the MCP tools."""

import asyncio
import time

from sqlalchemy import text

from app.lib.database import SessionFactory

from .schema import (
    HealthResponse,
    HealthStatus,
    LivenessResponse,
    ReadinessResponse,
    ServiceHealth,
)

DB_PROBE_TIMEOUT_SECONDS = 2.0


class HealthService:
    """Reports process health and probes the database when one is wired."""

    def __init__(
        self,
        *,
        version: str,
        environment: str,
        session_factory: SessionFactory | None = None,
    ) -> None:
        self._version = version
        self._environment = environment
        self._sessions = session_factory
        self._started = time.monotonic()

    @property
    def uptime_seconds(self) -> float:
        """Seconds since the service was constructed."""
        return time.monotonic() - self._started

    async def check(self) -> HealthResponse:
        """Comprehensive check: degraded when a dependency is unhealthy."""
        services: dict[str, ServiceHealth] = {}
        status = HealthStatus.HEALTHY
        if self._sessions is not None:
            db = await self._check_database()
            services["database"] = db
            if db.status is not HealthStatus.HEALTHY:
                status = HealthStatus.DEGRADED
        return HealthResponse(
            status=status,
            version=self._version,
            environment=self._environment,
            services=services,
            uptime_seconds=self.uptime_seconds,
        )

    def live(self) -> LivenessResponse:
        """The process is running."""
        return LivenessResponse()

    async def ready(self) -> ReadinessResponse:
        """Ready when the database (if any) answers."""
        if self._sessions is None:
            return ReadinessResponse(ready=True, message="No database configured")
        db = await self._check_database()
        if db.status is HealthStatus.HEALTHY:
            return ReadinessResponse(ready=True, message="Application is ready to serve requests")
        return ReadinessResponse(ready=False, message=f"Application not ready: {db.message}")

    async def _check_database(self) -> ServiceHealth:
        assert self._sessions is not None
        started = time.perf_counter()
        try:
            value = await asyncio.wait_for(self._select_one(), DB_PROBE_TIMEOUT_SECONDS)
        except TimeoutError:
            return ServiceHealth(
                name="database", status=HealthStatus.UNHEALTHY, message="Database probe timed out"
            )
        except Exception:  # noqa: BLE001 - a public probe reports, never raises or leaks
            return ServiceHealth(
                name="database", status=HealthStatus.UNHEALTHY, message="Database unavailable"
            )
        elapsed_ms = (time.perf_counter() - started) * 1000
        if value == 1:
            return ServiceHealth(
                name="database",
                status=HealthStatus.HEALTHY,
                message="Connection successful",
                response_time_ms=elapsed_ms,
            )
        return ServiceHealth(
            name="database", status=HealthStatus.UNHEALTHY, message="Unexpected query result"
        )

    async def _select_one(self) -> object:
        assert self._sessions is not None
        async with self._sessions() as session:
            result = await session.execute(text("SELECT 1"))
            return result.scalar()
