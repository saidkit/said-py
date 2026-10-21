"""Auth schemas - request and response shapes at the HTTP boundary."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72  # bcrypt's input limit
MAX_NAME_LENGTH = 200


def _normalize_email(value: str) -> str:
    """Addresses compare case-insensitively; store and look up one spelling."""
    return value.strip().lower()


def _bounded_password(value: str) -> str:
    """bcrypt rejects more than 72 bytes; refuse at the boundary, never as a 500."""
    if len(value.encode()) > MAX_PASSWORD_BYTES:
        raise ValueError(f"Password must be at most {MAX_PASSWORD_BYTES} bytes")
    return value


class UserCreate(BaseModel):
    """Registration input."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    email: EmailStr
    password: str = Field(
        min_length=MIN_PASSWORD_LENGTH,
        repr=False,
        exclude=True,
        json_schema_extra={"writeOnly": True},
    )
    full_name: str | None = Field(default=None, max_length=MAX_NAME_LENGTH)

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return _normalize_email(value)

    @field_validator("password")
    @classmethod
    def _strength(cls, value: str) -> str:
        _bounded_password(value)
        if not any(c.isupper() for c in value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in value):
            raise ValueError("Password must contain at least one digit")
        return value


class UserLogin(BaseModel):
    """Login input."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    email: EmailStr
    password: str = Field(
        max_length=MAX_PASSWORD_BYTES,
        repr=False,
        exclude=True,
        json_schema_extra={"writeOnly": True},
    )

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return _normalize_email(value)

    @field_validator("password")
    @classmethod
    def _bounded(cls, value: str) -> str:
        return _bounded_password(value)


class UserOut(BaseModel):
    """Public user shape; serialized from the ORM model."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    full_name: str | None
    is_active: bool
    is_admin: bool
    created_at: datetime


class Token(BaseModel):
    """Token pair returned by login and refresh."""

    access_token: str = Field(repr=False)
    refresh_token: str = Field(repr=False)
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    """Refresh input."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    refresh_token: str = Field(repr=False, exclude=True, json_schema_extra={"writeOnly": True})
