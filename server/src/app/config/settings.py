"""Application settings (pydantic-settings).

`load_settings()` is called once, in a composition root (`app.main.create_app` or
`app.mcp_server.build_server`). Features receive the values they need through their
constructors; nothing imports a module-level settings object.
"""

import json
from typing import Annotated, Any, Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

Environment = Literal["development", "staging", "production", "test"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

DEFAULT_SECRET_KEY = "change-me-in-production-use-openssl-rand-hex-32"
MIN_SECRET_KEY_BYTES = 32


class Settings(BaseSettings):
    """Typed settings read from the environment and an optional `.env` file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,  # a refused SECRET_KEY must not be echoed in the traceback
    )

    app_name: str = Field(default="said-py server", description="Application name")
    environment: Environment = Field(default="development", description="Environment name")
    log_level: LogLevel = Field(default="INFO", description="Logging level")
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        description="Allowed CORS origins",
    )
    database_url: str = Field(
        default="sqlite+aiosqlite:///./app.db",
        description="SQLAlchemy async database URL",
        repr=False,
        exclude=True,
    )
    database_echo: bool = Field(default=False, description="Echo SQL statements")
    secret_key: str = Field(
        default=DEFAULT_SECRET_KEY, description="JWT signing key", repr=False, exclude=True
    )
    algorithm: Literal["HS256", "HS384", "HS512"] = Field(
        default="HS256", description="JWT algorithm"
    )
    access_token_expire_minutes: int = Field(default=30, gt=0, description="Access token lifetime")
    refresh_token_expire_days: int = Field(default=7, gt=0, description="Refresh token lifetime")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, value: object) -> object:
        """Accept a JSON list, a comma-separated string, or a list."""
        if isinstance(value, str):
            text = value.strip()
            if text.startswith("["):
                return json.loads(text)
            return [origin.strip() for origin in text.split(",") if origin.strip()]
        return value

    @model_validator(mode="after")
    def _refuse_weak_secret_outside_development(self) -> "Settings":
        """Only `development` and `test` may run with the placeholder or a short key."""
        weak = (
            self.secret_key == DEFAULT_SECRET_KEY
            or len(self.secret_key.encode()) < MIN_SECRET_KEY_BYTES
        )
        if self.environment not in ("development", "test") and weak:
            raise ValueError(
                f"SECRET_KEY must be set to at least {MIN_SECRET_KEY_BYTES} bytes in "
                f"{self.environment} (e.g. `openssl rand -hex 32`)"
            )
        return self

    @property
    def is_production(self) -> bool:
        """True when running in production."""
        return self.environment == "production"

    @property
    def docs_enabled(self) -> bool:
        """OpenAPI docs are served outside production."""
        return not self.is_production


def load_settings(**overrides: Any) -> Settings:
    """Build the settings once, from the environment plus explicit overrides."""
    return Settings(**overrides)
