"""Write models reject surplus input without leaking credentials."""

import logging

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from app.config import Settings
from app.features.auth.schema import RefreshRequest, Token, UserCreate, UserLogin
from app.lib.database import SessionFactory
from app.main import create_app

SENTINEL = "SecretSentinel987"


@pytest.mark.parametrize("field", ["is_admin", "is_active", "hashed_password"])
async def test_registration_rejects_privilege_fields(client: AsyncClient, field: str) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "strict@example.com", "password": "Password123", field: SENTINEL},
    )
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert SENTINEL not in response.text


@pytest.mark.parametrize(
    ("route", "body"),
    [
        ("login", {"email": "none@example.com", "password": SENTINEL}),
        ("refresh", {"refresh_token": SENTINEL}),
    ],
)
async def test_other_write_models_reject_extras(
    client: AsyncClient, route: str, body: dict[str, str]
) -> None:
    response = await client.post(f"/api/v1/auth/{route}", json={**body, "unexpected": SENTINEL})
    assert response.status_code == 422
    assert SENTINEL not in response.text


def test_secret_representations(settings: Settings) -> None:
    models = [
        UserCreate(email="x@example.com", password=SENTINEL),
        UserLogin(email="x@example.com", password=SENTINEL),
        RefreshRequest(refresh_token=SENTINEL),
        Settings(
            _env_file=None,
            secret_key=SENTINEL,
            database_url=f"postgresql+asyncpg://u:{SENTINEL}@localhost/db",
        ),
    ]
    for model in models:
        assert SENTINEL not in repr(model)
        assert SENTINEL not in model.model_dump_json()
    token = Token(access_token=SENTINEL, refresh_token=SENTINEL, expires_in=60)
    assert SENTINEL not in repr(token)
    assert token.model_dump()["access_token"] == SENTINEL


def test_openapi_extras_and_coercion(settings: Settings, session_factory: SessionFactory) -> None:
    schemas = create_app(settings=settings, session_factory=session_factory).openapi()[
        "components"
    ]["schemas"]
    for name in ("UserCreate", "UserLogin", "RefreshRequest"):
        assert schemas[name]["additionalProperties"] is False
    with pytest.raises(ValidationError) as error:
        UserLogin(email="x@example.com", password=123)
    assert "input_value" not in str(error.value)
    assert (
        Settings(_env_file=None, access_token_expire_minutes="5").access_token_expire_minutes == 5
    )


async def test_unhandled_exception_logs_no_secret(
    settings: Settings, session_factory: SessionFactory, caplog: pytest.LogCaptureFixture
) -> None:
    logger = logging.getLogger("redaction-test")
    app = create_app(settings=settings, session_factory=session_factory, logger=logger)

    @app.get("/broken-secret")
    async def broken() -> None:
        raise ValueError(SENTINEL)

    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False), base_url="http://test"
    ) as client:
        response = await client.get("/broken-secret")
    assert response.status_code == 500
    assert SENTINEL not in response.text
    assert SENTINEL not in caplog.text
    assert "ValueError" in caplog.text
    assert "broken" in caplog.text  # the raising frame is named, its values are not


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("Aa1" + "x" * 69, 201),
        ("Aa1" + "x" * 70, 422),
        ("Aa1" + "é" * 34 + "x", 201),
        ("Aa1" + "é" * 35, 422),
    ],
)
async def test_utf8_password_boundary(client: AsyncClient, password: str, expected: int) -> None:
    response = await client.post(
        "/api/v1/auth/register", json={"email": "boundary@example.com", "password": password}
    )
    assert response.status_code == expected
    response = await client.post(
        "/api/v1/auth/login", json={"email": "boundary@example.com", "password": password}
    )
    assert response.status_code == (200 if expected == 201 else 422)
