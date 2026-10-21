"""Auth service - registration, authentication and JWT issuance.

Receives the session factory and the signing configuration through its constructor;
reads no settings module. Raises `AppError` for every business failure.
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
import jwt
from anyio import CapacityLimiter
from argon2 import PasswordHasher, extract_parameters
from argon2.exceptions import InvalidHashError, VerificationError
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.lib.database import SessionFactory, session_scope
from app.lib.errors import AppError
from app.lib.workers import run_bounded

from .models import User
from .schema import UserCreate

ACCESS = "access"
REFRESH = "refresh"
REQUIRED_CLAIMS = ["sub", "type", "iat", "exp"]
PASSWORD_WORKERS = 2
ARGON_MEMORY_KIB = 19456
ARGON_TIME_COST = 2
AUTH_ATTEMPTS = 3
BCRYPT_PREFIXES = ("$2a$", "$2b$", "$2y$")
DUMMY_PASSWORD_HASH = "$argon2id$v=19$m=19456,t=2,p=1$pmi9P9dtAbrh8pyu/8/H4g$hI0JH7zY2dfXmGtYSzO/xazhyhIo1oq0/AjZqrcW7J0"
DUMMY_BCRYPT_HASH = "$2b$12$.vZBSOrQC7NxhuCK7/fN/O4kRA8KMe9Hp/2mm5T54OHHIoPIkJtK."


def _hasher() -> PasswordHasher:
    return PasswordHasher(time_cost=ARGON_TIME_COST, memory_cost=ARGON_MEMORY_KIB, parallelism=1)


def _bcrypt_check(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:
        return False


def _argon_check(password: str, hashed: str) -> bool:
    try:
        params = extract_parameters(hashed)
        if (
            params.memory_cost > ARGON_MEMORY_KIB
            or params.time_cost > ARGON_TIME_COST
            or params.parallelism > 1
        ):
            return False
        return _hasher().verify(hashed, password)
    except (ValueError, InvalidHashError, VerificationError):
        return False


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
        password_limiter: CapacityLimiter | None = None,
        equalize_legacy_timing: bool = True,
    ) -> None:
        self._password_limiter = password_limiter or CapacityLimiter(PASSWORD_WORKERS)
        self._equalize_legacy_timing = equalize_legacy_timing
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
        """Argon2id hash; invoke only through a bounded worker."""
        return _hasher().hash(password)

    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify current or legacy credentials, treating corrupt hashes as invalid."""
        if hashed.startswith(BCRYPT_PREFIXES):
            return _bcrypt_check(password, hashed)
        if hashed.startswith("$argon2id$"):
            return _argon_check(password, hashed)
        return False

    def _verify_and_upgrade(
        self, password: str, hashed: str, active: bool
    ) -> tuple[bool, str | None]:
        legacy = hashed.startswith(BCRYPT_PREFIXES)
        valid = self.verify_password(password, hashed)
        if self._equalize_legacy_timing:
            # legacy, upgraded and unknown accounts all pay one bcrypt and one Argon2 check
            if legacy:
                _argon_check(password, DUMMY_PASSWORD_HASH)
            else:
                _bcrypt_check(password, DUMMY_BCRYPT_HASH)
        upgrade = (
            valid
            and active
            and (
                legacy or (hashed.startswith("$argon2id$") and _hasher().check_needs_rehash(hashed))
            )
        )
        return valid, self.hash_password(password) if upgrade else None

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
        # hash before any session opens: a request queued for a worker must not hold a connection
        hashed = await run_bounded(self._password_limiter, self.hash_password, data.password)
        async with session_scope(self._sessions) as session:
            existing = await session.scalar(select(User).where(User.email == data.email))
            if existing is not None:
                raise AppError.conflict("User with this email already exists", code="EMAIL_TAKEN")
            user = User(
                id=str(uuid.uuid4()),
                email=data.email,
                full_name=data.full_name,
                hashed_password=hashed,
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
        for _ in range(AUTH_ATTEMPTS):
            async with self._sessions() as session:
                user = await session.scalar(select(User).where(User.email == email))
            hashed = user.hashed_password if user is not None else DUMMY_PASSWORD_HASH
            valid, replacement = await run_bounded(
                self._password_limiter,
                self._verify_and_upgrade,
                password,
                hashed,
                user is not None and user.is_active,
            )
            if not valid or user is None:
                raise AppError.unauthorized("Invalid email or password", code="INVALID_CREDENTIALS")
            if not user.is_active:
                raise AppError.forbidden("User account is inactive", code="USER_INACTIVE")
            current: User | None
            async with session_scope(self._sessions) as session:
                if replacement is not None:
                    current = await session.scalar(
                        update(User)
                        .where(
                            User.id == user.id,
                            User.hashed_password == hashed,
                            User.is_active.is_(True),
                        )
                        .values(hashed_password=replacement)
                        .returning(User)
                    )
                else:
                    current = await session.scalar(
                        select(User).where(
                            User.id == user.id,
                            User.hashed_password == hashed,
                            User.is_active.is_(True),
                        )
                    )
            if current is not None:
                return current
        raise AppError.unauthorized("Credentials changed; retry login", code="INVALID_CREDENTIALS")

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
