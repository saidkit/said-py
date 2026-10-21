"""Bearer-token dependency factory.

`bearer_auth(decode)` returns a FastAPI dependency that yields the decoded token
payload or raises `AppError.unauthorized`. The decoder is injected by the
composition root (it belongs to the auth service), so this module knows no secret.
"""

from collections.abc import Callable
from typing import Annotated, Any

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.lib.errors import AppError

_scheme = HTTPBearer(auto_error=False)

TokenDecoder = Callable[[str], dict[str, Any]]
CurrentUser = Callable[..., Any]


def bearer_auth(decode: TokenDecoder) -> CurrentUser:
    """Build the `current_user` dependency around an injected decoder."""

    async def current_user(
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_scheme)],
    ) -> dict[str, Any]:
        if credentials is None or credentials.scheme.lower() != "bearer":
            raise AppError.unauthorized("Missing or invalid Authorization header")
        try:
            return decode(credentials.credentials)
        except AppError:
            raise
        except Exception as exc:
            raise AppError.unauthorized("Invalid or expired token") from exc

    return current_user
