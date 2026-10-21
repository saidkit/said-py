# Python server Code Conventions - said-py

## Core Philosophy

- **KISS** - simple solutions over complex ones.
- **YAGNI** - build only what's needed now.
- **MVP First** - working version, then iterate.
- **Function composition** - small, focused functions.
- **Type Safety** - Pydantic at the boundary, mypy strict inside.
- **Error Handling** - typed errors with the `AppError` class; specific exceptions, never a bare `except:`.

## Stack

| Concern    | Choice                                          |
|------------|-------------------------------------------------|
| Interpreter| Python >= 3.12                                   |
| Packaging  | uv - venv + lockfile + `uv run` (never pip / pipenv) |
| Framework  | FastAPI + Pydantic v2 + pydantic-settings       |
| Lint/format| ruff (format + lint, one tool)                  |
| Types      | mypy `--strict` (the only typechecker)          |
| Testing    | pytest + pytest-asyncio + pytest-cov + httpx    |
| MCP        | `mcp` (official SDK 2.x, `MCPServer`)                 |
| Storage    | SQLAlchemy 2 async (aiosqlite dev/test, asyncpg prod) |

---

## Feature Structure

Every feature lives in `server/src/app/features/<name>/` (feature structure: `ADR-PY-S03-feature-structure.md`):

- `server/src/app/features/<name>/`
  - `__init__.py`
  - `schema.py` - Pydantic request/response models (the boundary)
  - `models.py` - SQLAlchemy models (when the feature owns tables)
  - `service.py` - business logic (constructor DI)
  - `api.py` - HTTP: FastAPI router factory
  - `tools.py` - MCP: tools factory

Tests mirror it under `server/tests/features/<name>/` (`test_api.py`, `test_service.py`, `test_tools.py`).

---

## Layer: HTTP (FastAPI)

### Router Pattern
Routers are **factory functions** that receive the service and return an `APIRouter`:

```python
from fastapi import APIRouter, status

from .schema import UserCreate, UserOut
from .service import UsersService


def create_users_router(service: UsersService) -> APIRouter:
    router = APIRouter()

    @router.get("/", response_model=list[UserOut])
    async def list_users() -> list[UserOut]:
        return [UserOut.model_validate(u) for u in await service.list()]

    @router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED)
    async def create_user(body: UserCreate) -> UserOut:
        return UserOut.model_validate(await service.create(body))

    return router
```

### Service Pattern
Services are **classes** that receive dependencies via the constructor:

```python
class UsersService:
    def __init__(self, session_factory: SessionFactory) -> None:
        self._sessions = session_factory

    async def get(self, user_id: str) -> User:
        async with self._sessions() as session:
            user = await session.get(User, user_id)
        if user is None:
            raise AppError.not_found(f"User {user_id} not found")
        return user
```

### Composition Root (`main.py`)

```python
def create_app(settings: Settings | None = None, session_factory: SessionFactory | None = None) -> FastAPI:
    settings = settings or load_settings()
    session_factory = session_factory or build_session_factory(build_engine(settings.database_url))
    app = FastAPI(title=settings.app_name, version=__version__, lifespan=...)
    install_error_handlers(app, logger)
    app.include_router(create_health_router(HealthService(...)), prefix="/api/v1/health", tags=["health"])
    return app
```

The HTTP lifespan creates the schema and disposes an engine built by the factory in a `finally` block, including startup failures. A caller-supplied session factory remains caller-owned. Enter the lifespan explicitly in lifecycle tests; `ASGITransport` alone does not run it. CORS wraps the complete middleware stack, including the server-error handler, so allowed browser origins can read 500 envelopes.

### Configuration

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "said-py server"
    environment: Literal["development", "staging", "production", "test"] = "development"
    database_url: str = "sqlite+aiosqlite:///./app.db"
    secret_key: str = "change-me"
```

`load_settings()` is called once, in the composition root. Features receive what they need through their constructor, never by importing a module-level `settings`. Access-token minutes and refresh-token days must be positive; invalid lifetimes fail at settings validation, not after login. The abbreviated example above omits production secret validation; use the real `config/settings.py`, which rejects weak secrets outside development/test and hides input values in validation errors.

Configuration tests isolate process-environment settings as well as disabling implicit dotenv loading. Tests of environment or dotenv behavior supply their own inputs explicitly; `_env_file=None` alone does not isolate the process environment.

### Testing

```python
@pytest.fixture
async def client(session_factory: SessionFactory) -> AsyncIterator[AsyncClient]:
    app = create_app(settings=test_settings(), session_factory=session_factory)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def test_list_users(client: AsyncClient) -> None:
    res = await client.get("/api/v1/users/")
    assert res.status_code == 200
    assert isinstance(res.json(), list)
```

### Database

- **Engine + sessions**: `app/lib/database.py` (`build_engine`, `build_session_factory`)
- **Dev / test**: SQLite through aiosqlite (`sqlite+aiosqlite:///./app.db`, in-memory for tests)
- **Prod**: PostgreSQL through asyncpg (`DATABASE_URL`)
- **Schema**: `create_schema(engine)` at HTTP startup; PostgreSQL initializers take the same transaction-scoped advisory lock before existence checks and DDL, with a 30-second lock timeout. This coordinates replicas using this helper, not external DDL tools. It creates missing tables only; existing-table changes require a migration strategy.
- **Timestamps**: use `UTCDateTime` for aware UTC values across SQLite and PostgreSQL. Naive writes are rejected; SQLite's timezone-less stored values are interpreted as UTC on load, and offset-aware inputs are normalized before storage.
- **Container storage**: the image defaults to `/app/data/app.db`, owned by the non-root runtime user. Persist `/app/data` with a writable volume when using SQLite; shared multi-replica deployments use PostgreSQL.

---

## Layer: MCP (Model Context Protocol)

### Tools Pattern
A tools factory receives the service and returns callables that wrap the result in the envelope:

```python
from app.lib.mcp import McpToolResult, err, ok


def create_health_tools(service: HealthService) -> HealthTools:
    async def health_check() -> McpToolResult:
        try:
            result = await service.check()
        except AppError as e:
            return err(e)
        return ok(result.model_dump(mode="json"))

    return HealthTools(health_check=health_check)
```

### Tool arguments
The shipped `health_check` takes no arguments. For a tool that does, declare the input once in the feature `schema.py` and type the registered closure's flat argument with that field's own `FieldInfo`, so the SDK (mcp 2.x) validates at the argument boundary, carries the bound into the tool's JSON schema and raises a real `ToolError` on a bad value:

```python
class GreetInput(BaseModel):          # schema.py
    name: str = Field(min_length=1, max_length=100)


@server.tool(name="greet_hello")       # mcp_server.py
async def greet_hello(name: Annotated[str, GreetInput.model_fields["name"]]) -> CallToolResult:
    return _to_call_result(await tools.greet(GreetInput(name=name)))
```

A Pydantic model used directly as the parameter nests under its name in the input schema, and a `ValidationError` raised inside the tool body surfaces as an opaque `UnexpectedToolError`. Argument validation is the SDK's raise; R-MCP-04 (errors returned, never raised) covers domain errors only.

### Composition Root (`mcp_server.py`)

```python
def build_server(
    settings: Settings | None = None, session_factory: SessionFactory | None = None
) -> MCPServer:
    settings = settings or load_settings()
    server = MCPServer(name=settings.app_name, version=__version__)
    tools = create_health_tools(HealthService(..., session_factory=session_factory))

    @server.tool(name="health_check", description="Service health, including the database.")
    async def health_check() -> CallToolResult:
        return _to_call_result(await tools.health_check())  # McpToolResult -> the SDK's type

    return server
```

The real factory registers an SDK lifespan that disposes only its owned engine on exit, including exceptional exits. A directly invoked tool does not enter that lifespan. The locked SDK's stdio transport diverts stray stdout to stderr while serving; the subprocess regression runs with SQL echo enabled and requires stdout to contain only JSON-RPC. Keep logging off the wire when replacing the transport or upgrading the SDK.

### MCP Testing
Test the tools directly - no transport:

```python
async def test_health_check_envelope() -> None:
    tools = create_health_tools(HealthService(version="0.0.0", environment="test"))
    result = await tools.health_check()
    assert result.is_error is False
    assert json.loads(result.content[0].text)["status"] == "healthy"
```

---

## Generic Patterns (all layers)

### Import Order (ruff `isort` enforces it)

```python
# 1. Standard library
import asyncio
from datetime import UTC, datetime

# 2. Third-party
from fastapi import APIRouter
from pydantic import BaseModel, Field

# 3. First-party (absolute: lib, config, middleware, other features' schemas)
from app.lib.errors import AppError

# 4. Feature-local (relative within the feature)
from .schema import UserCreate
from .service import UsersService
```

### Error Handling

Use `AppError` for all business errors; the HTTP layer renders it as `{"error": ..., "code": ...}` at its status, the MCP layer returns it as an `is_error` result:

```python
raise AppError.not_found(f"Order {order_id} not found")
raise AppError.conflict("Duplicate email", code="EMAIL_TAKEN")
```

Authentication failures with status 401 include `WWW-Authenticate: Bearer` alongside the error envelope.

### Blocking work in async services

Use `await run_in_threadpool(...)` for bcrypt hashing and verification, including unknown-user password checks. Starlette delegates to AnyIO's bounded worker pool (40 shared worker tokens by default); synchronous helpers must never be called directly on a request's event loop. This bounds concurrent execution, not incoming request volume; production deployments still need admission control appropriate to their load.

### Schema Pattern

```python
class OrderCreate(BaseModel):
    number: str = Field(min_length=1)
    title: str = Field(min_length=1)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    number: str
    created_at: datetime
```

### Composition Root Rules
- Services receive deps via the constructor; routers and tool factories receive the service (no global imports)
- The entry point accepts overrides for testing
- **HTTP**: `create_app()` in `main.py`, routers mounted with `include_router(prefix="/api/v1/<feature>")`
- **MCP**: `build_server()` in `mcp_server.py`, tools registered with `server.tool(...)`

---

## Quality Requirements

- **Type hints** on every function and method; `mypy --strict` is the gate
- **Docstrings** on public modules, classes and functions
- **Specific exceptions** - never a bare `except:` or a catch-all that swallows
- **Tests** for every public behaviour; coverage floor in `pyproject.toml`
- **Descriptive names** for variables, functions and classes

## Forbidden practices

- **No `pip` / `pipenv` / `poetry`** - uv only
- **No module-level singletons** (`settings = Settings()`, a global engine or client) - the composition root builds them
- **No `os.environ` reads outside `config/`**
- **No global mutable state**
- **No bare `except:`** and no catch-all exception handling
- **No magic numbers** without a named constant
- **No inheritance deeper than two levels**
- **No manual request parsing** - Pydantic models at the boundary
- **No business logic in routers or tool registration** - keep it in services
- **No cross-feature service / router / tools imports** - DI via the composition root
- **No domain-specific code in `lib/`**
- **No `Any`** where a precise type exists; narrow `object` instead
- **No commits without an explicit user request**

---

## Documentation Standards

- **Root README**: project overview + quick start + a pointer to `server/README.md`
- **Service README**: setup, commands, API docs for that service only
- Never copy-paste between READMEs; layer the information (overview -> details)

---

## Quality gates

Before marking tasks complete (definitions in `docs/qa/feature-qa-checklist.md`):
- [ ] Tests pass (`make test`) - R-GATE-TEST
- [ ] Type-check passes (`make typecheck`) - R-GATE-TYPECHECK
- [ ] Lint clean (`make lint`) - R-GATE-LINT
- [ ] Formatted (`make format`) - R-GATE-FORMAT

```bash
cd server && make pre-commit   # all four
```

---

## References

- `docs/adr/ADR-PY-S02-python-project-setup.md` - stack decisions
- `docs/adr/ADR-PY-S03-feature-structure.md` - feature pattern details
- `docs/adr/ADR-PY-S05-dependency-injection.md` - composition root mechanics
