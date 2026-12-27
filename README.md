# said-py - Structured AI Delivery for Python

AI-native **Python** starter: FastAPI, Pydantic v2, SQLAlchemy 2 (async), the official `mcp` SDK.
Self-contained - its own conventions, ADRs, scaffold, and AI development guide (`CLAUDE.md`).

Requires: the `said` plugin >= 1.0.1 (the task and spec forms of the templates are those of 1.0.0; 1.0.1 checks that a process is on).

## Quickstart

```bash
git clone <your-fork> said-py
cd said-py/server
make setup        # uv venv from the lockfile + .env from .env.example
make pre-commit   # format, lint, mypy --strict, pytest
make dev          # HTTP server: http://localhost:8000/docs
make mcp          # MCP server over stdio
```

Python 3.12 is the compatibility floor; `.python-version` and Docker select 3.13. [uv](https://docs.astral.sh/uv/) installs the development dependency group from the checked-in lock. Setup and quality commands reject stale metadata; after an intentional metadata/dependency change, run `uv lock` and review its diff. `--frozen` is not a freshness check.

## What's included

### Documentation (`docs/`)
- **`CLAUDE.md`** - AI development guide and the `## Lane` block (entry point for Claude Code)
- **`conventions.md`** - code patterns, import rules, the composition-root discipline
- **`process-<id>.md`** - the process this repo runs, imported by `CLAUDE.md` § Process; the starter ships a TODO there, a project replaces it at setup (`/said:setup --fix`)
- **`idea.md` / `vision.md`** - project context templates
- **`adr/ADR-PY-SXX`** - STARTER ADRs, provided by the starter (repository structure, Python project setup, feature structure, versions and upgrades, dependency injection, pure service modules, release procedure)
- **`ux/feature-ux-rules.md`** - the surface-contract registry: `api` and `mcp` sections, each with its recipe-form Checker
- **`qa/feature-qa-checklist.md`** - the `R-GATE-*` definitions, the gates `make pre-commit` runs
- **Feature templates** - spec and task-log templates under `docs/features/`

### Server app (`server/`)
- **Core**: FastAPI + Pydantic v2 + pydantic-settings, ruff, mypy `--strict`, pytest (asyncio, coverage floor)
- **Both layers**: HTTP (`main.py`, `create_app()`) + MCP (`mcp_server.py`, `build_server()`) composition roots over one service per feature
- **Example features**: `health/` (dual layer: router + `health_check` tool) and `auth/` (register, login, refresh, me, logout; JWT + Argon2id, legacy bcrypt login upgrades)
- **Infrastructure**: `lib/errors.py` (`AppError`), `lib/mcp.py` (`ok()` / `err()` envelope), `lib/database.py` (async engine + session factory), `config/settings.py`, `middleware/` (error envelope, request log, bearer auth)
- **Storage**: SQLAlchemy 2 typed models; SQLite (`aiosqlite`) by default, PostgreSQL (`asyncpg`) through `DATABASE_URL`
- **Deployment**: `Dockerfile` (uv multi-stage, non-root) + `docker-compose.yml` (api + PostgreSQL)

## Composable layers

Start with Core, add layers as needed:

| Layer             | Add when                   | Key files                                   |
|-------------------|----------------------------|---------------------------------------------|
| **HTTP**          | Building an HTTP API       | `main.py`, `<feature>/api.py`               |
| **MCP**           | Building Claude Code tools | `mcp_server.py`, `<feature>/tools.py`       |
| **Storage: DB**   | Need a database            | `lib/database.py`, `<feature>/models.py`    |
| **External API**  | Wrapping a 3rd-party API   | Pure service module (ADR-PY-S06)            |
| **Deployment**    | Containerizing             | `Dockerfile`, `docker-compose.yml`          |

## Adding a feature

```
server/src/app/features/<name>/
  schema.py     # Pydantic request / response / tool-input models
  models.py     # SQLAlchemy models (only if the feature owns tables)
  service.py    # the one source of behaviour, dependencies via the constructor
  api.py        # create_<name>_router(service, ...) -> APIRouter, mounted at /api/v1/<name>
  tools.py      # create_<name>_tools(service) -> frozen dataclass of async callables returning McpToolResult
server/tests/features/<name>/
  test_api.py   # endpoint tests through the in-process ASGI client
  test_tools.py # tool tests asserting the ok() / err() envelope
```

Wire the router in `create_app()` and the tools in `build_server()`; nothing imports a module-level
singleton (`ADR-PY-S05`).

## Switching to PostgreSQL

```bash
# 1. Point DATABASE_URL at Postgres in server/.env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/appdb

# 2. Or run the composed stack (production settings: a real SECRET_KEY is required)
export SECRET_KEY=$(openssl rand -hex 32)
cd server && make docker-dev

# 3. Add Alembic when the schema outgrows create_all()
uv add alembic && uv run alembic init -t async migrations
```

PostgreSQL replicas coordinate initial table creation using a transaction-scoped advisory lock (30-second wait limit). This is not schema migration: existing-table changes require a separate migration strategy. SQLite is for a single application instance; the container's default database is `/app/data/app.db`. Mount a writable volume at `/app/data` to persist it, or set `DATABASE_URL` to PostgreSQL. The container runs as UID 1000, so bind-mount permissions must allow that user to write.

Run the real concurrent-startup regression with Docker available:

```bash
cd server
uv run --locked pytest --postgres
```

It creates and removes its own disposable PostgreSQL container. The normal test run skips this Docker-dependent check; the MCP stdio subprocess regression runs by default.

## Commands

From `server/`, run through `make` (the command facade over `uv run`):

```bash
cd server
make dev          # HTTP dev server with reload
make mcp          # MCP server (stdio)
make test         # R-GATE-TEST
make lint         # R-GATE-LINT
make format       # rewrite; format-check verifies - R-GATE-FORMAT
make typecheck    # R-GATE-TYPECHECK (mypy --strict)
make pre-commit   # all gates
make openapi      # write openapi.json
```

## After cloning

1. Update `server/pyproject.toml` name, `APP_NAME` in `server/.env.example`, `docs/idea.md`, and `docs/vision.md`.
2. Set a real `SECRET_KEY` (`openssl rand -hex 32`); every environment except development and test refuses the placeholder.
3. Keep or delete the example features (`server/src/app/features/health/`, `auth/`); `health/` is the dual-layer reference.
4. **Switch the process on:** run `/said:setup --fix`. It offers `docs/process-said.md` or a process file of your own, and on your yes writes the import line in place of the TODO under `## Process` in `CLAUDE.md`. Until then `/said:setup` reports a BLOCKER.
5. Create your first feature spec: `docs/features/<FEAT>-01.md` from `docs/features/template.md`.
6. Read `CLAUDE.md`, then `docs/adr/README.md` for the decision landscape.

## License

MIT - see LICENSE
