"""Auth service - registration, authentication and JWT issuance.

Receives the session factory and the signing configuration through its constructor;
reads no settings module. Raises `AppError` for every business failure.
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
import jwt
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from app.lib.database import SessionFactory, session_scope
from app.lib.errors import AppError

from .models import User
from .schema import UserCreate

ACCESS = "access"
REFRESH = "refresh"
REQUIRED_CLAIMS = ["sub", "type", "iat", "exp"]
# Public dummy hash, never an account credential; matches bcrypt's default work factor.
DUMMY_PASSWORD_HASH = "$2b$12$.vZBSOrQC7NxhuCK7/fN/O4kRA8KMe9Hp/2mm5T54OHHIoPIkJtK."


class AuthService:
    """User lifecycle and token operations."""

    def __init__(
        self,
        session_factory: SessionFactory,
        *,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
        refresh_token_expire_days: int = 7,
    ) -> None:
        self._sessions = session_factory
        self._secret = secret_key
        self._algorithm = algorithm
        self._access_ttl = timedelta(minutes=access_token_expire_minutes)
        self._refresh_ttl = timedelta(days=refresh_token_expire_days)

    @property
    def access_token_expires_in(self) -> int:
        """Access token lifetime in seconds (for the token response)."""
        return int(self._access_ttl.total_seconds())

    # Passwords

    @staticmethod
    def hash_password(password: str) -> str:
        """bcrypt hash."""
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Constant-time compare against a bcrypt hash."""
        return bcrypt.checkpw(password.encode(), hashed.encode())

    # Tokens

    def create_access_token(self, user: User) -> str:
        """Short-lived token carrying the user id and email."""
        return self._encode({"sub": user.id, "email": user.email, "type": ACCESS}, self._access_ttl)

    def create_refresh_token(self, user: User) -> str:
        """Long-lived token used only to mint a new access token."""
        return self._encode(
            {"sub": user.id, "email": user.email, "type": REFRESH}, self._refresh_ttl
        )

    def decode_token(self, token: str) -> dict[str, Any]:
        """Verify signature, expiry and the required claims; `AppError.unauthorized` otherwise."""
        try:
            payload: dict[str, Any] = jwt.decode(
                token,
                self._secret,
                algorithms=[self._algorithm],
                options={"require": REQUIRED_CLAIMS},
            )
        except jwt.PyJWTError as exc:
            raise AppError.unauthorized("Invalid or expired token") from exc
        if not isinstance(payload.get("sub"), str):
            raise AppError.unauthorized("Invalid or expired token")
        return payload

    def decode_access_token(self, token: str) -> dict[str, Any]:
        """The bearer dependency's decoder: an access token only, never a refresh token."""
        payload = self.decode_token(token)
        if payload.get("type") != ACCESS:
            raise AppError.unauthorized("Invalid or expired token")
        return payload

    def _encode(self, claims: dict[str, Any], ttl: timedelta) -> str:
        now = datetime.now(UTC)
        return jwt.encode(
            {**claims, "iat": now, "exp": now + ttl}, self._secret, algorithm=self._algorithm
        )

    # Users

    async def register(self, data: UserCreate) -> User:
        """Create a user; conflict on a duplicate email."""
        async with session_scope(self._sessions) as session:
            existing = await session.scalar(select(User).where(User.email == data.email))
            if existing is not None:
                raise AppError.conflict("User with this email already exists", code="EMAIL_TAKEN")
            user = User(
                id=str(uuid.uuid4()),
                email=data.email,
                full_name=data.full_name,
                hashed_password=await run_in_threadpool(self.hash_password, data.password),
            )
            session.add(user)
            try:
                await session.flush()
            except IntegrityError as exc:  # a concurrent registration won the unique index
                raise AppError.conflict(
                    "User with this email already exists", code="EMAIL_TAKEN"
                ) from exc
            await session.refresh(user)
            return user

    async def authenticate(self, email: str, password: str) -> User:
        """Return the active user for valid credentials; 401 otherwise, 403 when inactive."""
        async with self._sessions() as session:
            user = await session.scalar(select(User).where(User.email == email))
        hashed = user.hashed_password if user is not None else DUMMY_PASSWORD_HASH
        valid = await run_in_threadpool(self.verify_password, password, hashed)
        if not valid or user is None:
            raise AppError.unauthorized("Invalid email or password", code="INVALID_CREDENTIALS")
        if not user.is_active:
            raise AppError.forbidden("User account is inactive", code="USER_INACTIVE")
        return user

    async def get_user(self, user_id: str) -> User:
        """Fetch by id; 404 when missing."""
        async with self._sessions() as session:
            user = await session.get(User, user_id)
        if user is None:
            raise AppError.not_found("User not found", code="USER_NOT_FOUND")
        return user

    async def get_active_user(self, user_id: str) -> User:
        """Fetch by id; 404 when missing, 403 when deactivated."""
        user = await self.get_user(user_id)
        if not user.is_active:
            raise AppError.forbidden("User account is inactive", code="USER_INACTIVE")
        return user

    async def refresh(self, refresh_token: str) -> User:
        """Validate a refresh token and return its active user."""
        try:
            payload = self.decode_token(refresh_token)
        except AppError as exc:
            raise AppError.unauthorized(
                "Invalid refresh token", code="INVALID_REFRESH_TOKEN"
            ) from exc
        if payload.get("type") != REFRESH:
            raise AppError.unauthorized("Invalid refresh token", code="INVALID_REFRESH_TOKEN")
        return await self.get_active_user(payload["sub"])
