"""HTTP composition root - all dependency wiring happens here.

Run with `uvicorn --factory app.main:create_app`; tests call `create_app(...)` with
their own settings and session factory. There is no module-level app or settings.
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import Settings, load_settings
from app.features.auth.api import create_auth_router
from app.features.auth.service import AuthService
from app.features.health.api import create_health_router
from app.features.health.service import HealthService
from app.lib.database import SessionFactory, build_engine, build_session_factory, create_schema
from app.lib.logger import build_logger
from app.middleware.auth import bearer_auth
from app.middleware.error_handler import install_error_handlers
from app.middleware.request_logger import RequestLoggerMiddleware


def create_app(
    settings: Settings | None = None,
    session_factory: SessionFactory | None = None,
    logger: logging.Logger | None = None,
) -> FastAPI:
    """Build the application; every argument is an override for tests."""
    settings = settings or load_settings()
    logger = logger or build_logger("app", settings.log_level)
    if session_factory is None:
        engine = build_engine(settings.database_url, echo=settings.database_echo)
        session_factory = build_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        await create_schema(session_factory.kw["bind"])
        logger.info("%s v%s starting (%s)", settings.app_name, __version__, settings.environment)
        yield
        logger.info("%s shutting down", settings.app_name)

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url="/redoc" if settings.docs_enabled else None,
        openapi_url="/openapi.json" if settings.docs_enabled else None,
        lifespan=lifespan,
    )

    app.add_middleware(RequestLoggerMiddleware, logger=logger)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    install_error_handlers(app, logger)

    health = HealthService(
        version=__version__, environment=settings.environment, session_factory=session_factory
    )
    auth = AuthService(
        session_factory,
        secret_key=settings.secret_key,
        algorithm=settings.algorithm,
        access_token_expire_minutes=settings.access_token_expire_minutes,
        refresh_token_expire_days=settings.refresh_token_expire_days,
    )
    current_user = bearer_auth(auth.decode_access_token)

    app.include_router(create_health_router(health), prefix="/api/v1/health", tags=["health"])
    app.include_router(create_auth_router(auth, current_user), prefix="/api/v1/auth", tags=["auth"])

    @app.get("/", tags=["root"])
    async def root() -> dict[str, str]:
        """Service banner."""
        return {"name": settings.app_name, "version": __version__, "status": "ok"}

    _document_error_envelope(app)
    return app


def _document_error_envelope(app: FastAPI) -> None:
    """Make the OpenAPI document say what the error handlers do: 422 is `{error, code, details}`."""
    original = app.openapi

    def openapi() -> dict[str, Any]:
        schema = original()
        schemas = schema.setdefault("components", {}).setdefault("schemas", {})
        schemas["HTTPValidationError"] = {
            "title": "HTTPValidationError",
            "type": "object",
            "required": ["error", "code", "details"],
            "properties": {
                "error": {"type": "string"},
                "code": {"type": "string", "const": "VALIDATION_ERROR"},
                "details": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {"loc": {"type": "array"}, "msg": {"type": "string"}},
                    },
                },
            },
        }
        schemas.pop("ValidationError", None)
        return schema

    app.openapi = openapi  # type: ignore[method-assign]
