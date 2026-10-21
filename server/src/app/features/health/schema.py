"""Health schemas - the boundary shapes for both layers."""

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class HealthStatus(StrEnum):
    """Overall or per-service health."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class ServiceHealth(BaseModel):
    """One dependency's health."""

    name: str
    status: HealthStatus
    message: str | None = None
    response_time_ms: float | None = None


class HealthResponse(BaseModel):
    """The comprehensive health report."""

    status: HealthStatus
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    version: str
    environment: str
    services: dict[str, ServiceHealth] = Field(default_factory=dict)
    uptime_seconds: float


class LivenessResponse(BaseModel):
    """Liveness probe."""

    alive: bool = True
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ReadinessResponse(BaseModel):
    """Readiness probe."""

    ready: bool
    message: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class HealthCheckInput(BaseModel):
    """The MCP tool takes no arguments; the schema exists so the tool has one."""
