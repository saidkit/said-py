# Technical Architecture

## System Design

Python backend with feature-based architecture, designed for AI-native development. Stackable: additional layers (for example a frontend SPA) may be added as sibling directories at use-time.

## Technology Stack

- **Interpreter**: Python 3.12+ managed by uv (lockfile, reproducible setup)
- **Framework**: FastAPI + Pydantic v2 (validation at the boundary, OpenAPI for free)
- **Testing**: pytest + httpx in-process client
- **Formatting / lint**: ruff
- **Type checking**: mypy strict

## Optional Layers (add as needed)

- **MCP**: the official `mcp` SDK - Claude Code tools over stdio, or MCP-over-HTTP for a hosted server
- **Storage**: SQLAlchemy 2 async (SQLite dev, PostgreSQL prod)
- **Container**: Docker (multi-stage uv build)

## Stacked Layers (clone-into-project)
- **Frontend**: none shipped; a self-contained SPA template can be cloned as `web/` beside `server/` and gitignored

## Core Principles

- **Type Safety**: Pydantic schemas at every boundary, mypy strict inside
- **Composition Root**: all DI in the entry points, no module-level singletons
- **Feature-Based**: each feature is self-contained in `features/<name>/`
- **Developer Experience**: hot reload, fast tests, one tool per concern
- **Composability**: stacks under any frontend; zero coupling to frontend internals

## Architecture Decisions

See `docs/adr/` for detailed architectural decisions.
