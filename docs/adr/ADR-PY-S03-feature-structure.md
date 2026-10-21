# ADR-PY-S03: Feature Structure

**Date:** 2026-10-20
**Status:** Accepted
**Deciders:** Development Team

## Problem

Establish a consistent structure for business features that provides clear boundaries, testability, and scales from simple CRUD to complex domain logic - regardless of delivery layer (HTTP API, MCP server, or both).

## Decision

**One universal feature structure in `server/src/app/features/`. Layer-specific files are optional add-ons, not separate patterns.**

Core principles:
1. All business logic lives in `features/<name>/` - never at `app/` root
2. Business logic lives in services, not in routing or tool-registration code
3. Dependencies are injected, not imported as singletons
4. Pydantic validates at the boundary (HTTP request or MCP tool input)
5. Tests call business logic directly, and the HTTP layer through the in-process client

---

## Feature Module Structure

Every feature lives in `server/src/app/features/<name>/`:

- `server/src/app/features/<name>/`
  - `__init__.py`
  - `schema.py` - Pydantic request/response schemas (the boundary)
  - `models.py` - SQLAlchemy models (when the feature owns tables)
  - `service.py` - Business logic, data access (constructor DI)
  - `api.py` - FastAPI router factory (when the HTTP layer is active)
  - `tools.py` - MCP tools factory (when the MCP layer is active)
- `server/tests/features/<name>/`
  - `__init__.py`
  - `test_api.py` - Route tests through the ASGI client
  - `test_service.py` - Service tests with injected fakes
  - `test_tools.py` - MCP tool tests asserting the ok() / err() envelope

Not every feature needs every file. Skip what's not needed:
- Pure internal service (no external surface) -> skip `api.py` / `tools.py`
- No persistent state -> skip `models.py`
- Simple input -> schemas may be small, but they still live in `schema.py` (the surface rules cite it)

### File Responsibilities

| File | Contains | NEVER contains |
|---|---|---|
| `schema.py` | Pydantic models for input and output shapes | Business logic, ORM models |
| `models.py` | SQLAlchemy models the feature owns | Models of other features |
| `service.py` | Business logic, data access, domain operations | Layer concerns (HTTP status, MCP envelope) |
| `api.py` | A `create_<name>_router(service)` factory, calls the service | Business logic, direct data access |
| `tools.py` | A `create_<name>_tools(service)` factory, calls the service | Business logic, direct data access |

### File Naming

Files carry role names inside a feature directory (`health/service.py`, `auth/service.py`): the package path is the identifier, and Python's import system already namespaces them (`app.features.auth.service`). The directory is mandatory; a flat `features/<name>.py` module is not used.

---

## Project Layout

- `server/src/app/`
  - `__init__.py` - version
  - `main.py` - HTTP composition root: create_app()
  - `mcp_server.py` - MCP composition root: build_server()
  - `config/`
    - `settings.py` - Settings (pydantic-settings) + load_settings()
  - `lib/` - Domain-agnostic utilities only
    - `errors.py` - AppError with status + code
    - `mcp.py` - ok() / err() envelope helpers
    - `logger.py` - logging setup
    - `database.py` - engine + session factory builders
  - `middleware/`
    - `error_handler.py` - AppError -> {error, code} at its status
    - `request_logger.py`
    - `auth.py` - bearer-token dependency
  - `features/` - ALL business logic
    - `health/`
    - `auth/`

Infrastructure (`main.py`, `mcp_server.py`, `config/`, `lib/`, `middleware/`) stays at `app/` root. Business logic goes in `features/`. No exceptions.

---

## Service Pattern

Services are **classes with constructor injection**:

```python
# features/orders/service.py
class OrdersService:
    def __init__(self, session_factory: SessionFactory) -> None:
        self._sessions = session_factory

    async def list(self, status: str | None = None) -> list[Order]:
        async with self._sessions() as session:
            ...
```

---

## Layer-Specific Entry Points

### HTTP router (when the HTTP layer is active)

Router files are **factory functions** returning an `APIRouter` bound to a service:

```python
# features/orders/api.py
def create_orders_router(service: OrdersService) -> APIRouter:
    router = APIRouter()

    @router.get("/", response_model=list[OrderOut])
    async def list_orders(status: str | None = None) -> list[OrderOut]:
        return [OrderOut.model_validate(o) for o in await service.list(status)]

    return router
```

Wired in the composition root:

```python
# main.py
orders = OrdersService(session_factory)
app.include_router(create_orders_router(orders), prefix="/api/v1/orders", tags=["orders"])
```

### MCP tools (when the MCP layer is active)

Tool files are **factory functions** returning tool callables that wrap the service result in the envelope:

```python
# features/orders/tools.py
def create_orders_tools(service: OrdersService) -> OrdersTools:
    async def list_orders(args: ListOrdersInput) -> McpToolResult:
        try:
            return ok([o.model_dump() for o in await service.list(args.status)])
        except AppError as e:
            return err(e)
    return OrdersTools(list_orders=list_orders)
```

Wired in the composition root:

```python
# mcp_server.py
tools = create_orders_tools(orders)
server.tool(name="orders_list", description="List orders")(tools.list_orders)
```

### Both Layers

A feature can have both `api.py` and `tools.py` if it is exposed via HTTP and MCP simultaneously. The service is shared - both entry points call the same business logic. `features/health/` is the exemplar.

---

## Type Ownership

**Schemas and models belong to the feature that defines and produces them.**

- `OrderOut`, `OrderCreate` -> `features/orders/schema.py`
- `AppError` -> `lib/errors.py` (generic utility)

**Rules:**
1. No root-level dump modules. Do NOT create `app/types.py` or `app/schemas.py` as a catch-all.
2. YAGNI for types. Do not pre-create schemas for features that don't exist yet.
3. Another feature may import a schema (type-only use); it never imports another feature's service.

---

## `lib/` Scope

`lib/` contains **domain-agnostic utilities only** - code with no knowledge of business concepts.

**Belongs in `lib/`:** `errors.py`, `mcp.py`, `logger.py`, `database.py`.
**Does NOT belong in `lib/`:** domain parsers, loaders, business validation -> the feature's `service.py`.

**Test:** if the code references a business concept (order, user, invoice), it's not a library.

---

## Cross-Feature Dependencies

**Features never import directly from each other's service, router or tools.** Cross-feature communication flows through the composition root via dependency injection (ADR-PY-S05).

```python
# WRONG - reports reaches into orders
from app.features.orders.service import OrdersService

# RIGHT - reports declares what it needs, the composition root provides it
class ReportDeps(Protocol):
    async def recent_orders(self, since: datetime) -> list[Order]: ...

def create_reports_router(service: ReportsService, deps: ReportDeps) -> APIRouter: ...
```

**Allowed cross-feature imports:** `schema.py` (type-only use), `lib/*`.
**Forbidden cross-feature imports:** `service.py`, `api.py`, `tools.py`.

---

## Import Rules

- **Within a feature:** relative imports - `from .service import OrdersService`
- **Cross-feature schemas:** `from app.features.orders.schema import OrderOut`
- **lib / config / middleware:** absolute `app.lib.*`, `app.config.*`, `app.middleware.*`
- **No circular imports** between features
- **No `sys.path` tricks**; `src/` is the package root through the build backend

---

## Adding a New Feature

1. Create `src/app/features/<name>/` with `__init__.py`
2. Write `schema.py` - Pydantic input/output models
3. Write `models.py` if the feature owns tables
4. Write `service.py` - business logic with constructor DI
5. Write `api.py` (HTTP) and/or `tools.py` (MCP) - layer entry points
6. Wire in the composition root: create the service, include the router, register the tools
7. Write tests under `tests/features/<name>/`

## Consequences

**Positive:**
- One pattern to learn - works for HTTP, MCP or both
- Predictable file locations for humans and LLMs
- Clear separation: infrastructure at `app/` root, business logic in `features/`
- Layer-specific files are optional - the same service works for HTTP, MCP or pure internal use

**Negative:**
- More files per feature than a single-module approach
- A feature directory is required even for small features

## Related

- ADR-PY-S01: Repository structure
- ADR-PY-S02: Python project setup
- ADR-PY-S05: Dependency injection (the mechanics)
