# ADR-PY-S02: Python Project Setup

**Date:** 2026-10-20
**Status:** Accepted
**Deciders:** Development Team

## Problem

Choose the runtime, package manager, tooling and per-layer dependencies for a Python service that prioritizes developer experience, type safety and AI-native development, with a setup that reproduces from a clean clone.

## Decision

**Core: Python 3.12+ + uv + FastAPI + Pydantic v2 + ruff + mypy (strict) + pytest**
**Layers add their own dependencies as needed.**

### Core (always present)

| Concern | Choice | Why |
|---|---|---|
| Interpreter | Python >= 3.12 | Modern typing (`type` statements, generics syntax), `datetime.UTC`, `tomllib` |
| Package manager | uv | Fast resolver, lockfile, managed venv, one tool for install / run / lock |
| Web framework | FastAPI | Async, Pydantic-native validation, OpenAPI generation built in |
| Validation / settings | Pydantic v2 + pydantic-settings | Runtime validation at the boundary; typed settings from env |
| Format / lint | ruff | One Rust-based tool replaces black + isort + flake8 |
| Type checking | mypy `--strict` | One typechecker, strict from day one |
| Testing | pytest + pytest-asyncio + pytest-cov + httpx | Async tests, in-process ASGI client, coverage floor |

### Layer: MCP

| Concern | Choice | Why |
|---|---|---|
| Protocol | `mcp` (official Python SDK 2.x, `MCPServer`) | Official SDK; stdio and HTTP transports; Pydantic-typed tool inputs |

### Layer: Storage (DB)

| Concern | Choice | Why |
|---|---|---|
| ORM | SQLAlchemy 2 (async) | Mature, typed 2.0 API, async sessions |
| Dev / test DB | SQLite via aiosqlite | Zero-config local development and in-memory tests |
| Prod DB | PostgreSQL via asyncpg | Production-grade relational storage |
| Migrations | Alembic (not wired in the starter) | Standard SQLAlchemy migration tool; add when the schema outgrows `create_all` |

### Layer: Deployment

| Concern | Choice | Why |
|---|---|---|
| Container | Docker, multi-stage with uv | Minimal image, non-root runtime user |

## Key Rationale

### Why uv over pip / poetry / conda
- One binary for venv creation, dependency resolution, lockfile and `uv run` execution.
- A committed `uv.lock` makes `make setup` reproducible from a clean clone - the starter's most important guarantee.
- Drop-in compatible with the standard `pyproject.toml` metadata.

### Why FastAPI
- Pydantic models validate at the boundary and generate the OpenAPI contract at the same time.
- Dependency injection (`Depends`) composes with the composition-root pattern (ADR-PY-S05).
- Async first, which the SQLAlchemy async engine and httpx test client both expect.

### Why ruff + mypy strict, and nothing else
- ruff formats and lints in one pass; the `pyproject.toml` `select` list is the house style.
- One typechecker: a second (pyright) with a different strictness produces two truths. mypy strict is the gate.

### Why pytest with the in-process ASGI client
- `httpx.AsyncClient` with `ASGITransport` exercises routes without a socket.
- Tests build the app through `create_app(...)` with test dependencies, never by patching module globals (ADR-PY-S05).

## Project Configuration

Everything lives in `server/pyproject.toml`: project metadata, runtime dependencies, the `dev` group (`[dependency-groups]`), Ruff, mypy, pytest and coverage configuration. Python 3.12 is the support floor; `server/.python-version` and Docker select 3.13. The starter ships no CI; verify both interpreters by running the quality chain on each before a release (`uv run --locked --python 3.12 ...` and the pinned 3.13). `server/uv.lock` is committed. Setup and execution use `--locked` to reject stale metadata without rewriting the lock; `--frozen` skips that freshness check. Dependency changes deliberately regenerate the lock with `uv lock`. Docker excludes the development group with `--no-dev`.

### Commands (`server/Makefile`)

```bash
make setup        # uv sync --locked --group dev (refuses a stale lockfile)
make dev          # uv run uvicorn --factory app.main:create_app --reload
make mcp          # uv run python -m app.mcp_server
make test         # uv run pytest
make format       # uv run ruff format src tests + ruff check --fix
make lint         # uv run ruff check src tests
make typecheck    # uv run mypy (strict; packages and mypy_path from pyproject)
make pre-commit   # format-check + lint + typecheck + test
make openapi      # write openapi.json from the app
```

## Consequences

**Positive:**
- Reproducible setup from a clean clone (lockfile + pinned interpreter).
- End-to-end type safety: Pydantic at every boundary, mypy strict inside.
- One formatter, one linter, one typechecker.
- Layer-specific deps only installed when needed.

**Negative:**
- uv is younger than pip; teams used to poetry relearn one tool.
- SQLAlchemy async adds ceremony for simple CRUD compared to raw SQL.
- The MCP SDK evolves quickly; pin it and re-verify on upgrade.

## Related

- ADR-PY-S01: Repository structure (multi-repo layer composition)
- ADR-PY-S03: Feature structure
- ADR-PY-S05: Dependency injection (why tests go through `create_app`)
