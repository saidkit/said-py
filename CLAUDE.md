# CLAUDE.md - said-py Development Guide

## Lane
SAID lane definition. Every path below is relative to this lane's root.

- SAID.lane:         py
- SAID.version:      said@1.0.1
- SAID.starter:      said-py@0.5.0
- SAID.docs-root:    docs/
- SAID.mounts:       [server/]
- SAID.feature-spec: docs/features/<id>.md
- SAID.task-log:     docs/features/<id>.tasks.md
- SAID.working:      docs/working/<id>/
- SAID.id-shape:     <FEAT><NN>-<LANE>-<NN>
- SAID.adr-prefix:   ADR-<LANE>-*
- SAID.surface:      api
- SAID.reviewers:    [api-schema]
- SAID.commands:     cd server && make pre-commit
- SAID.profile:      code

## Project Overview
**Project**: said-py - Structured AI Delivery for Python
**Vision**: Generic starter for AI-native Python service development with structured workflows
**Architecture**: Composable layers - Core (uv + FastAPI + Pydantic + ruff + mypy + pytest) + optional: MCP, Storage, External API, Deployment

**Composability**: Other layers (for example a frontend SPA) may be added as sibling directories with their own `CLAUDE.md`. Each stacked layer is fully self-contained - see that directory's `CLAUDE.md` when working there.

### The dual layer: one service, HTTP and/or MCP

A feature's business logic lives once in `service.py` (+ `schema.py`). The delivery layers are **optional adapters over that one service**, added per feature:

- **`api.py`** - the HTTP layer (a FastAPI `APIRouter`, mounted under `/api/v1/<feature>`).
- **`tools.py`** - the MCP layer (a `create_<feature>_tools(service)` factory whose methods wrap the service result in `ok()` / `err()` from `lib/mcp.py`).

`features/health/` is the exemplar - it ships **both** adapters over one `service.py`; `features/auth/` ships **only** the HTTP router. A feature adds the MCP layer without duplicating the core; a behaviour is defined once and exposed per layer.

### Surface pick at roll time (SAID)

Which surface a deploying project declares in its lane block is a **deployment-topology** choice, not an architecture one:

- **Hosted server** (an HTTP API, optionally MCP-over-HTTP on the same transport) -> `surface: api`, gated by the `api-schema` Checker (`http-call` capture) in `docs/ux/feature-ux-rules.md`.
- **Local tool server** (stdio MCP the client spawns) -> `surface: mcp`, gated by the `mcp` Checker (`process-spawn` capture) in the registry's `mcp` section.

**This starter ships `surface: api`** (see the `## Lane` block) - that stays as the default. A project that deploys said-py as a stdio tool server flips its own lane to `surface: mcp` / `reviewers: [mcp]`; a hosted deployment keeps `api`. Either way the registry ships both rule sets and both Checkers, so the consumer picks without re-authoring the contract.

## Quick Start
Start with **this file only**. Then load deeper context by task - see **Implementation References** (what to read before changing code) and **Context Loading** (what to load, when).

## Implementation References (Check BEFORE changing code)

| Creating/Changing...                        | Read First                                        |
|---------------------------------------------|---------------------------------------------------|
| Project structure                           | `docs/adr/ADR-PY-S01-repository-structure.md`     |
| Python setup / tooling                      | `docs/adr/ADR-PY-S02-python-project-setup.md`     |
| New business feature                        | `docs/adr/ADR-PY-S03-feature-structure.md`        |
| External API wrappers                       | `docs/adr/ADR-PY-S06-pure-service-modules.md`     |
| DI: deps, mocks, stubs                      | `docs/adr/ADR-PY-S05-dependency-injection.md`     |
| Coding conventions (how-to, code patterns)  | `docs/conventions.md`                             |
| Architecture overview                       | `docs/vision.md`                                  |
| Quality-gate definitions (`R-GATE-*`)       | `docs/qa/feature-qa-checklist.md`                 |
| The surface contract (api / mcp rules)      | `docs/ux/feature-ux-rules.md`                     |

## Context Loading Strategy

**Start light -> add as needed -> keep the working set lean (< ~50k tokens).**
When this starter is stacked under a root orchestrator, the root owns progressive loading - trim this to a pointer.

**1. Session start (always):** this guide.

**2. Add by task type:**
- Code review / understanding -> `docs/conventions.md`
- Architecture -> `docs/vision.md` + `docs/idea.md` + `docs/adr/`

**3. Load implementation files (only when editing):**
- Feature work -> `server/src/app/features/<name>/`
- Infrastructure -> `server/src/app/lib/` + `server/src/app/middleware/`

## File Structure
- `docs/`
  - `idea.md` - business context (why)
  - `vision.md` - technical architecture (what)
  - `conventions.md` - code patterns (how)
  - `process-<id>.md` - the process this repo runs, imported by `CLAUDE.md` § Process
  - `features/` - the process's specs, task logs and templates (§ Process): read `README.md` for structure reference
  - `qa/feature-qa-checklist.md` - `R-GATE-*` definitions
  - `ux/feature-ux-rules.md` - surface-contract registry (`api`, `mcp`) + `ux/README.md`
  - `adr/ADR-PY-SXX-topic.md` - STARTER ADRs, came with the starter
  - `adr/ADR-<LANE>-00x-topic.md` - the lane's own ADRs

## Navigation Map

| Type              | Location                            | Load When                             |
|-------------------|-------------------------------------|---------------------------------------|
| Feature code      | `server/src/app/features/<name>/`   | building a feature                    |
| Infrastructure    | `server/src/app/lib/`               | editing shared libraries              |
| Configuration     | `server/src/app/config/`            | editing settings resolution           |
| Middleware        | `server/src/app/middleware/`        | web layer: editing middleware         |
| Database          | `server/src/app/lib/database.py`    | storage layer: engine and sessions    |
| Tests             | `server/tests/` (mirrors `src/app`) | writing/debugging tests               |
| ADRs              | `docs/adr/ADR-<LANE>-XXX-topic.md`  | an architectural decision             |

## Development Commands

All commands run from `server/` directory:

```bash
cd server && make setup          # Create the venv and install (uv)
cd server && make dev            # Start the HTTP dev server (uvicorn, reload)
cd server && make mcp            # Start the MCP server (stdio)
cd server && make test           # Run all tests (pytest, coverage)
cd server && make test-one K=<expr>  # Re-run the matching tests (pytest -k); nothing matched fails
cd server && make format         # Format code (ruff)
cd server && make lint           # Lint code (ruff)
cd server && make typecheck      # Type-check (mypy --strict)
cd server && make pre-commit     # format + lint + typecheck + test
cd server && make openapi        # Write openapi.json from the app
```

## Significant ADRs (skill-referenced)

This table binds SAID STARTER ADRs shortnames -> this lane's concrete ADR file

| SAID shortname | This project's ADR file | Consumed by |
|---|---|---|
| feature-structure-ADR | `docs/adr/ADR-PY-S03-feature-structure.md` | `/said:impl` |
| service-adapter-ADR | `docs/adr/ADR-PY-S05-dependency-injection.md` | `/said:impl` |
| earn-its-place-ADR | - not yet promoted; the threshold is stated in `docs/adr/README.md` | `/said:review-qa` |

`service-adapter-ADR` companion: `docs/adr/ADR-PY-S06-pure-service-modules.md` defines the external-API wrapper shape; S05 carries the injection/mocking discipline the skills cite (tests wire deps at the composition root through `create_app(...)` overrides, **never** by patching module globals).

A rule line or a task cites either the shortname or the ADR path. The mechanical gates are the `R-GATE-*` rules of `docs/qa/feature-qa-checklist.md`, run by the lane's gate command, `make pre-commit`.

## Core Principles
- **Context Efficiency** - Load only what you need
- **KISS** - Simple solutions over complex
- **MVP First** - Working version, then improve
- **Test Everything** - Untested code is broken code
- **Type Safety** - Pydantic at the boundary for runtime validation, mypy strict for compile-time

## Claude Code Reminders
- **Before each implementation step, re-read `## Earned rules` and name the ids you apply.**
- **Before starting a unit of work (feature, task)**, re-read the process rules (`## Process rules` of the imported process).
- **Context Management**: Start with this guide only, add incrementally
- **File Loading**: Only load files you're actively editing
- **Quality Gates**: Always run `cd server && make pre-commit` before marking complete
- **Read First**: Always read files before editing them
- **Diagrams**: Use Mermaid or nested outlines - NEVER ASCII art/pseudographics
- **Markdown**: one line per paragraph; bullets one line each; no hard-wrap; prefer lists over tables - use tables only when necessary

## Documentation Rules
IMPORTANT: NEVER use ASCII/Unicode box-drawing characters for diagrams.
Use instead:
1. **Mermaid** (preferred for complex flows)
2. **Nested outlines** (simpler alternative)

## Quality Gates
Before marking complete (definitions and `verify:` commands in `docs/qa/feature-qa-checklist.md`):
- [ ] `make test` pass - R-GATE-TEST
- [ ] `make typecheck` clean - R-GATE-TYPECHECK
- [ ] `make lint` clean - R-GATE-LINT
- [ ] `make format-check` clean - R-GATE-FORMAT
- [ ] No merge conflicts

---

**Usage Philosophy**: Start minimal, expand thoughtfully, clean up regularly.

---

## Earned rules
Full context in linked ADR or files:
- **R-PY-01** - Dependency injection: all dependencies flow through the composition root (`main.py` for HTTP, `mcp_server.py` for MCP) -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-02** - Services receive dependencies via constructor injection; routers and tool factories are functions that receive the service -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-03** - Never import a module-level singleton (settings, engine, client) from a feature - always receive it through the composition root -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-04** - HTTP layer: the composition root is `create_app()` in `main.py`; tests build the app with overrides, never by patching globals -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-05** - MCP layer: the composition root is `mcp_server.py`, where services are created and tools registered -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-RELEASE-01** - Releases of this repo follow its release ADR -> docs/adr/ADR-PY-S07-release-procedure.md
- **R-COMMIT-01** - Commits follow the process's rule R-PROCESS-COMMIT -> CLAUDE.md#process

## Process
The process this repo runs (how work is planned, built, checked and closed) is the file imported below.
<!--To change the process, write `docs/process-<id>.md` and import it instead (`ADR-PY-S01` § The process is a file the instructions import). The starter ships the TODO below; a project replaces it with the live line at setup (`/said:setup --fix`). -->
<!--TODO: @docs/process-<id>.md-->

<!-- PROJECT-SPECIFIC SECTION - intentionally empty in the said-py starter.
     A consuming app appends its Route Map / Data model / Key Files here
     (one file = template + project section). -->

## Hard constraints
<!-- Custom standing directives for this project, one line each (for example "never run a test against the developer's own database"). They bind every session, agent and process; a broken one is a P0 in any review. Empty until the project defines one. -->
