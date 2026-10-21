"""Auth HTTP endpoints: register, login, refresh, me, logout and the error envelope."""

from httpx import AsyncClient


async def _register(client: AsyncClient, payload: dict[str, str]) -> dict[str, object]:
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201, response.text
    body: dict[str, object] = response.json()
    return body


async def _login(client: AsyncClient, email: str, password: str) -> dict[str, object]:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    body: dict[str, object] = response.json()
    return body


async def test_register_returns_public_user(
    client: AsyncClient, user_payload: dict[str, str]
) -> None:
    user = await _register(client, user_payload)
    assert user["email"] == user_payload["email"]
    assert user["is_active"] is True
    assert "hashed_password" not in user
    assert "password" not in user


async def test_register_duplicate_email_is_409_with_code(
    client: AsyncClient, user_payload: dict[str, str]
) -> None:
    await _register(client, user_payload)
    response = await client.post("/api/v1/auth/register", json=user_payload)
    assert response.status_code == 409
    assert response.json() == {
        "error": "User with this email already exists",
        "code": "EMAIL_TAKEN",
    }


async def test_register_weak_password_is_422_envelope(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register", json={"email": "weak@example.com", "password": "password"}
    )
    assert response.status_code == 422
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["details"]


async def test_login_wrong_password_is_401_with_envelope(
    client: AsyncClient, user_payload: dict[str, str]
) -> None:
    await _register(client, user_payload)
    response = await client.post(
        "/api/v1/auth/login", json={"email": user_payload["email"], "password": "Wrong1234"}
    )
    assert response.status_code == 401
    assert response.json() == {"error": "Invalid email or password", "code": "INVALID_CREDENTIALS"}


async def test_login_unknown_email_is_401_same_message(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/login", json={"email": "nobody@example.com", "password": "Password123"}
    )
    assert response.status_code == 401
    assert response.json()["code"] == "INVALID_CREDENTIALS"


async def test_login_then_me_and_logout(client: AsyncClient, user_payload: dict[str, str]) -> None:
    await _register(client, user_payload)
    tokens = await _login(client, user_payload["email"], user_payload["password"])
    assert tokens["token_type"] == "bearer"
    assert tokens["expires_in"] == 300
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    me = await client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == user_payload["email"]

    logout = await client.post("/api/v1/auth/logout", headers=headers)
    assert logout.status_code == 204


async def test_me_without_token_is_401(client: AsyncClient) -> None:
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHORIZED"


async def test_me_with_garbage_token_is_401(client: AsyncClient) -> None:
    response = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not.a.jwt"})
    assert response.status_code == 401


async def test_refresh_mints_new_access_token(
    client: AsyncClient, user_payload: dict[str, str]
) -> None:
    await _register(client, user_payload)
    tokens = await _login(client, user_payload["email"], user_payload["password"])
    response = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert response.status_code == 200
    assert response.json()["refresh_token"] == tokens["refresh_token"]
    assert response.json()["access_token"]


async def test_refresh_rejects_access_token(
    client: AsyncClient, user_payload: dict[str, str]
) -> None:
    await _register(client, user_payload)
    tokens = await _login(client, user_payload["email"], user_payload["password"])
    response = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["access_token"]}
    )
    assert response.status_code == 401
    assert response.json()["code"] == "INVALID_REFRESH_TOKEN"
