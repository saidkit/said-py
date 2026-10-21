# ADR-PY-S05: Dependency Injection

**Date:** 2026-10-20
**Status:** Accepted
**Deciders:** Development Team

## Rule

All dependencies flow through the composition root (`main.py` for HTTP, `mcp_server.py` for MCP). Features declare what they need. The entry point wires implementations. Tests wire fakes through the same entry point. No feature imports a module-level singleton.

## 1. Declare Deps

A service receives its collaborators in its constructor. A router or tools factory that needs functions from other features declares a `Protocol`:

```python
# features/reports/api.py
class ReportDeps(Protocol):
    async def recent_orders(self, since: datetime) -> list[Order]: ...          # from features/orders
    async def send_notification(self, to: str, message: str) -> None: ...      # from a future feature

def create_reports_router(service: ReportsService, deps: ReportDeps) -> APIRouter: ...
```

**Where `Deps` lives:** in the entry-point file, next to the factory. Not in `schema.py` - it is this feature's contract, not a shared type.

## 2. Wire in the Composition Root

`create_app()` is the ONLY function that imports from multiple feature services:

```python
# main.py
def create_app(
    settings: Settings | None = None,
    session_factory: SessionFactory | None = None,
) -> FastAPI:
    settings = settings or load_settings()
    session_factory = session_factory or build_session_factory(settings)

    health = HealthService(version=__version__, environment=settings.environment)
    auth = AuthService(session_factory, secret_key=settings.secret_key, ...)

    app = FastAPI(...)
    app.include_router(create_health_router(health), prefix="/api/v1/health")
    app.include_router(create_auth_router(auth), prefix="/api/v1/auth")
    return app
```

The module exposes no module-level `app`: uvicorn builds it through the factory (`uvicorn --factory app.main:create_app`, what `make dev` and the Dockerfile run), so nothing imports a half-built app at import time.

The MCP composition root does the same with `build_server(settings) -> MCPServer`, registering each feature's tools.

## 3. Test with Fakes

Build the app with test dependencies through the same function. No patching of module globals, no `monkeypatch` on settings:

```python
@pytest.fixture
async def client(test_session_factory: SessionFactory) -> AsyncIterator[AsyncClient]:
    app = create_app(settings=test_settings(), session_factory=test_session_factory)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
```

Service tests construct the service with a fake collaborator and call it directly.

## 4. Stub Missing Deps

When a dep doesn't exist yet, write a no-op in the composition root:

```python
async def send_notification(to: str, message: str) -> None:  # stub until notifications ships
    return None
```

When the real feature ships: delete the stub, add the import. Zero changes to consumers.

## 5. FastAPI `Depends`

`Depends` is for **per-request** values (the current user, a request-scoped session), resolved from objects the composition root already injected. It is not a service locator: a feature never calls `Depends(get_settings)` on a module-level `settings`; the settings reach the feature through its constructor.

## 6. When NOT to Use a Deps Protocol

- A feature with no cross-feature deps (only its own service) -> pass the service alone
- A domain-agnostic utility (`lib/errors.py`, `lib/mcp.py`) -> import directly, no DI needed

## DO / DON'T

| DO | DON'T |
|----|-------|
| Declare a `Protocol` in the entry-point file | Put deps in `schema.py` |
| Wire everything in `create_app()` / `build_server()` | Import another feature's `service.py` from routers or tools |
| Pass fakes through `create_app(...)` overrides | `monkeypatch` module globals or `app.dependency_overrides` on a singleton |
| Stub missing deps as inline no-ops in the composition root | Use feature flags or placeholder modules |
| Pass the service alone when there are no cross-feature deps | Add an empty `Deps` protocol for consistency |

## Allowed Cross-Feature Imports

```
api.py / tools.py   -> own service, own schema, lib/*
service.py          -> own schema, own models, lib/*
schema.py           -> pydantic only (+ another feature's schema for type-only use)
tests               -> anything (prefer constructing through create_app / the service)
main.py / mcp_server.py -> everything (composition roots)

Cross-feature: schema.py only
Cross-feature: service.py, api.py, tools.py -> FORBIDDEN (use DI)
```

## Related

- ADR-PY-S03 (declares the DI principle and cross-feature rules - this ADR explains the mechanics)
- ADR-PY-S04 (external API modules - follow the same DI pattern)
