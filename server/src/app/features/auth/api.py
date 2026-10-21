"""Auth feature - HTTP entry point (FastAPI router factory)."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, status

from app.lib.errors import ErrorResponse
from app.middleware.auth import CurrentUser

from .schema import RefreshRequest, Token, UserCreate, UserLogin, UserOut
from .service import AuthService

Responses = dict[int | str, dict[str, Any]]


def create_auth_router(service: AuthService, current_user: CurrentUser) -> APIRouter:
    """Build the router over an injected service and the bearer dependency."""
    router = APIRouter(
        responses={422: {"model": ErrorResponse, "description": "Validation failed"}}
    )
    unauthorized: Responses = {
        401: {"model": ErrorResponse, "description": "Missing or invalid token"}
    }
    forbidden: Responses = {403: {"model": ErrorResponse, "description": "Inactive account"}}
    not_found: Responses = {404: {"model": ErrorResponse, "description": "User not found"}}

    @router.post(
        "/register",
        response_model=UserOut,
        status_code=status.HTTP_201_CREATED,
        summary="Register a new user",
        responses={409: {"model": ErrorResponse, "description": "Email already registered"}},
    )
    async def register(body: UserCreate) -> UserOut:
        """Create a user account."""
        return UserOut.model_validate(await service.register(body))

    @router.post(
        "/login",
        response_model=Token,
        summary="User login",
        responses={**unauthorized, **forbidden},
    )
    async def login(body: UserLogin) -> Token:
        """Authenticate and receive a token pair."""
        user = await service.authenticate(body.email, body.password)
        return Token(
            access_token=service.create_access_token(user),
            refresh_token=service.create_refresh_token(user),
            expires_in=service.access_token_expires_in,
        )

    @router.post(
        "/refresh",
        response_model=Token,
        summary="Refresh the access token",
        responses={**unauthorized, **forbidden, **not_found},
    )
    async def refresh(body: RefreshRequest) -> Token:
        """Mint a new access token from a valid refresh token."""
        user = await service.refresh(body.refresh_token)
        return Token(
            access_token=service.create_access_token(user),
            refresh_token=body.refresh_token,
            expires_in=service.access_token_expires_in,
        )

    @router.get(
        "/me",
        response_model=UserOut,
        summary="Current user",
        responses={**unauthorized, **forbidden, **not_found},
    )
    async def me(claims: Annotated[dict[str, Any], Depends(current_user)]) -> UserOut:
        """The authenticated user's profile."""
        return UserOut.model_validate(await service.get_active_user(str(claims["sub"])))

    @router.post(
        "/logout",
        status_code=status.HTTP_204_NO_CONTENT,
        summary="User logout",
        responses=unauthorized,
    )
    async def logout(_claims: Annotated[dict[str, Any], Depends(current_user)]) -> None:
        """Stateless JWT: the client discards its tokens; add a denylist here if needed."""
        return None

    return router
