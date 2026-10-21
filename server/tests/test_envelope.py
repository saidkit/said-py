"""Every error leaves as `{error, code}`, framework errors included; OpenAPI says so too."""

from httpx import AsyncClient


async def test_unknown_route_wears_the_envelope(client: AsyncClient) -> None:
    response = await client.get("/nope")
    assert response.status_code == 404
    assert response.json() == {"error": "Not Found", "code": "NOT_FOUND"}


async def test_wrong_method_wears_the_envelope(client: AsyncClient) -> None:
    response = await client.get("/api/v1/auth/login")
    assert response.status_code == 405
    assert response.json()["code"] == "METHOD_NOT_ALLOWED"


async def test_openapi_documents_the_error_shapes(client: AsyncClient) -> None:
    schema = (await client.get("/openapi.json")).json()
    validation = schema["components"]["schemas"]["HTTPValidationError"]
    assert validation["required"] == ["error", "code", "details"]
    register = schema["paths"]["/api/v1/auth/register"]["post"]["responses"]
    assert {"201", "409", "422"} <= set(register)
    me = schema["paths"]["/api/v1/auth/me"]["get"]["responses"]
    assert {"401", "403", "404"} <= set(me)
    assert "503" in schema["paths"]["/api/v1/health/ready"]["get"]["responses"]
