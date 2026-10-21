"""Health feature - HTTP entry point (FastAPI router factory)."""

from typing import Any

from fastapi import APIRouter, Response, status

from .schema import HealthResponse, HealthStatus, LivenessResponse, ReadinessResponse
from .service import HealthService


def create_health_router(service: HealthService) -> APIRouter:
    """Build the router over an injected service."""
    router = APIRouter()

    degraded: dict[int | str, dict[str, Any]] = {
        503: {"model": HealthResponse, "description": "A dependency is unhealthy"}
    }

    @router.get(
        "/", response_model=HealthResponse, summary="Comprehensive health check", responses=degraded
    )
    async def health_check(response: Response) -> HealthResponse:
        """Overall status plus each dependency; 503 when degraded."""
        result = await service.check()
        if result.status is not HealthStatus.HEALTHY:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return result

    @router.get("/live", response_model=LivenessResponse, summary="Liveness probe")
    async def liveness() -> LivenessResponse:
        """The process is up."""
        return service.live()

    @router.get(
        "/ready",
        response_model=ReadinessResponse,
        summary="Readiness probe",
        responses={503: {"model": ReadinessResponse, "description": "Not ready"}},
    )
    async def readiness(response: Response) -> ReadinessResponse:
        """Dependencies answer; 503 when not ready."""
        result = await service.ready()
        if not result.ready:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return result

    return router
