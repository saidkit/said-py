"""Global error handlers - every error leaves as `{"error": ..., "code": ...}`."""

import logging
import traceback
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ASGIApp, Receive, Scope, Send

from app.lib.errors import AppError


def sanitize_server_exceptions(app: ASGIApp) -> ASGIApp:
    """Prevent the ASGI server from logging raw HTTP exception values after a 500."""

    async def wrapped(scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await app(scope, receive, send)
            return
        try:
            await app(scope, receive, send)
        except Exception:  # noqa: BLE001 - sanitize the last-resort HTTP boundary
            raise RuntimeError(
                "Unhandled HTTP application error; see sanitized application log"
            ) from None

    return wrapped


def install_error_handlers(app: FastAPI, logger: logging.Logger) -> None:
    """Register the uniform error envelope on the app."""

    @app.exception_handler(AppError)
    async def _app_error(_request: Request, exc: AppError) -> JSONResponse:
        logger.warning("%s %s", exc.code, exc.message)
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.message, "code": exc.code},
            headers={"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None,
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": "Validation failed",
                "code": "VALIDATION_ERROR",
                "details": [
                    {"loc": list(e.get("loc", ())), "msg": str(e.get("msg", ""))}
                    for e in exc.errors()
                ],
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        """Framework errors (404 unknown route, 405 wrong method) wear the same envelope."""
        code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(exc.status_code, "HTTP_ERROR")
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": str(exc.detail), "code": code},
            headers=dict(exc.headers or {}),
        )

    @app.exception_handler(Exception)
    async def _unhandled(_request: Request, exc: Exception) -> JSONResponse:
        # frame names and lines only; the exception value may carry credentials
        frames = " <- ".join(
            f"{Path(frame.filename).name}:{frame.lineno} {frame.name}"
            for frame in reversed(traceback.extract_tb(exc.__traceback__)[-5:])
        )
        logger.error("Unhandled error (%s) at %s", type(exc).__name__, frames)
        return JSONResponse(
            status_code=500, content={"error": "Internal server error", "code": "INTERNAL_ERROR"}
        )
