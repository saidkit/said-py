"""Shared MCP tool-result envelope.

A tool returns `McpToolResult`: text content holding a JSON document, plus `is_error`.
Errors are returned through `err()`, never raised out of a tool - the inverse of the
HTTP layer, which raises `AppError` at a status.
"""

import json
from typing import Any, Literal

from pydantic import BaseModel, Field

from .errors import AppError


class TextContent(BaseModel):
    """One text block of a tool result."""

    type: Literal["text"] = "text"
    text: str


class McpToolResult(BaseModel):
    """The envelope every tool returns."""

    content: list[TextContent] = Field(default_factory=list)
    structured_content: dict[str, Any] | None = None
    is_error: bool = False

    def payload(self) -> Any:
        """Parse the first text block back into a Python value (tests and callers)."""
        return json.loads(self.content[0].text) if self.content else None


def ok(data: dict[str, Any]) -> McpToolResult:
    """Wrap a JSON object in structured output and equivalent compatibility text."""
    text = json.dumps(data, allow_nan=False)
    return McpToolResult(content=[TextContent(text=text)], structured_content=json.loads(text))


def err(error: AppError) -> McpToolResult:
    """Wrap a domain error as a result, never raised."""
    return McpToolResult(content=[TextContent(text=json.dumps(error.to_dict()))], is_error=True)
