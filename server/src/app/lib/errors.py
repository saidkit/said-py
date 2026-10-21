"""Typed application error - one class for both delivery layers.

The HTTP layer renders an `AppError` as `{"error": message, "code": code}` at its
status; the MCP layer returns it as an `is_error` tool result. Services raise it;
routers and tools never build ad-hoc error payloads.
"""

from typing import Any, Self

from pydantic import BaseModel


class AppError(Exception):
    """A business error carrying an HTTP status and a machine-readable code."""

    def __init__(self, status_code: int, message: str, code: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.code = code

    @classmethod
    def bad_request(cls, message: str, code: str = "BAD_REQUEST") -> Self:
        """400."""
        return cls(400, message, code)

    @classmethod
    def unauthorized(cls, message: str = "Unauthorized", code: str = "UNAUTHORIZED") -> Self:
        """401."""
        return cls(401, message, code)

    @classmethod
    def forbidden(cls, message: str = "Forbidden", code: str = "FORBIDDEN") -> Self:
        """403."""
        return cls(403, message, code)

    @classmethod
    def not_found(cls, message: str = "Not found", code: str = "NOT_FOUND") -> Self:
        """404."""
        return cls(404, message, code)

    @classmethod
    def conflict(cls, message: str = "Conflict", code: str = "CONFLICT") -> Self:
        """409."""
        return cls(409, message, code)

    @classmethod
    def internal(cls, message: str = "Internal server error", code: str = "INTERNAL_ERROR") -> Self:
        """500."""
        return cls(500, message, code)

    def to_dict(self) -> dict[str, str | int]:
        """The wire shape both layers render."""
        return {"error": self.message, "code": self.code, "status_code": self.status_code}


class ErrorResponse(BaseModel):
    """The wire shape of every error: `{error, code}` (+ `details` on a 422)."""

    error: str
    code: str
    details: list[dict[str, Any]] | None = None
