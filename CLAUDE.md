# CLAUDE.md - said-py Development Guide

## Lane

Single lane - this project is one lane. Every path below is relative to this lane's root.

- SAID.lane:         py
- SAID.version:      said@0.26.0
- SAID.starter:      said-py@0.1.1
- SAID.docs-root:    docs/
- SAID.mounts:       [server/]
- SAID.feature-spec: docs/features/<id>.md
- SAID.task-log:     docs/features/<id>.tasks.md
- SAID.working:      docs/working/<id>/
- SAID.id-shape:     <FEAT><NN>-PY-<NN>
- SAID.adr-prefix:   ADR-PY-*
- SAID.surface:      api
- SAID.reviewers:    [api-schema]
- SAID.commands:     cd server && make pre-commit
- SAID.profile:      code

A **lane** is a tree that owns a full SAID cycle. Single-lane work is `said!`; `flow!` is for a feature spanning **two or more task logs**. A stacked layer (for example a frontend SPA in a sibling directory) is a separate lane with its own `CLAUDE.md`.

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
| Feature spec template                       | `docs/features/template.md`                       |
| Quality-gate definitions (`R-GATE-*`)       | `docs/qa/feature-qa-checklist.md`                 |
| The surface contract (api / mcp rules)      | `docs/ux/feature-ux-rules.md`                     |

## Context Loading Strategy

**Start light -> add as needed -> keep the working set lean (< ~50k tokens).**
When this starter is stacked under a root orchestrator, the root owns progressive loading - trim this to a pointer.

**1. Session start (always):** this guide.

**2. Add by task type:**
- Code review / understanding -> `docs/conventions.md`
- Feature development -> `docs/conventions.md` + `docs/features/<FEAT>-<NN>.md`
- New feature -> `docs/conventions.md` + `ADR-PY-S03` + `docs/features/template.md`
- Architecture -> `docs/vision.md` + `docs/idea.md` + `docs/adr/`

**3. Load implementation files (only when editing):**
- Feature work -> `server/src/app/features/<name>/`
- Infrastructure -> `server/src/app/lib/` + `server/src/app/middleware/`

## File Structure
- `docs/`
  - `idea.md` - business context (why)
  - `vision.md` - technical architecture (what)
  - `conventions.md` - code patterns (how)
  - `features/` - `README.md` (structure reference), `template.md`, `template-tasks.md`, `<FEAT>-<NN>.md` specs and `.tasks.md` logs
  - `qa/feature-qa-checklist.md` - `R-GATE-*` definitions
  - `ux/feature-ux-rules.md` - surface-contract registry (`api`, `mcp`) + `ux/README.md`
  - `adr/ADR-PY-SXX-topic.md` - architecture decisions

## Navigation Map

| Type              | Location                            | Load When                             |
|-------------------|-------------------------------------|---------------------------------------|
| Feature specs     | `docs/features/<FEAT>-<NN>.md`      | working on that feature               |
| Feature code      | `server/src/app/features/<name>/`   | building a feature                    |
| Infrastructure    | `server/src/app/lib/`               | editing shared libraries              |
| Configuration     | `server/src/app/config/`            | editing settings resolution           |
| Middleware        | `server/src/app/middleware/`        | web layer: editing middleware         |
| Database          | `server/src/app/lib/database.py`    | storage layer: engine and sessions    |
| Tests             | `server/tests/` (mirrors `src/app`) | writing/debugging tests               |
| ADRs              | `docs/adr/ADR-PY-XXX-topic.md`      | an architectural decision             |

## Development Commands

All commands run from `server/` directory:

```bash
cd server && make setup          # Create the venv and install (uv)
cd server && make dev            # Start the HTTP dev server (uvicorn, reload)
cd server && make mcp            # Start the MCP server (stdio)
cd server && make test           # Run all tests (pytest, coverage)
cd server && make format         # Format code (ruff)
cd server && make lint           # Lint code (ruff)
cd server && make typecheck      # Type-check (mypy --strict)
cd server && make pre-commit     # format + lint + typecheck + test
cd server && make openapi        # Write openapi.json from the app
```

## Workflow Process
1. **Analyze** - Understand the task (load minimal context)
2. **Plan** - Propose implementation (add relevant context)
3. **Wait** - Get approval before coding
4. **Implement** - Follow `docs/conventions.md`
5. **Test** - Verify functionality
6. **Update** - Update feature progress
7. **Commit** - Save to branch (only when asked)

## SAID workflow - the `said:` plugin
This template is the **context spine** (`docs/conventions.md`, `docs/adr/`, `docs/features/`, `docs/working/`); the **`said:` plugin** drives the phases *over* that spine. Each command reads/writes the specific part of the context - invoke the phase you're in.

- **Triage** (find where a bug/behavior lives) -> `/said:triage`
- **Phase 1 - Scope** -> `/said:scope-refine` (from a handoff / current branch) or `/said:scope-grill` (ideate a thin idea) -> writes `docs/working/<feature>/scope.md`
- **Phase 2 - Architect** -> `/said:architect` (`scope.md` -> `docs/features/<FEAT>-<NN>.md` + `<FEAT>-<NN>.tasks.md`); `/said:add-task` to append a task discovered mid-flight
- **Phase 3 - Implement** -> `/said:impl` (drive a task `Todo -> Done` under TDD); `/said:review-ux` (the surface gate, here the `api-schema` Checker)
- **Phase 3.5 - Verify** -> `/said:review-qa` (quality gates + `### Fix` integrity) then `/said:accept` (acceptance-criteria contract)
- **Phase 4 - Debrief** -> `/said:debrief` (feature retro; backport lessons into `docs/adr/` + `docs/conventions.md`)

The **Workflow Process** above is the lightweight per-change loop; the `said:` phases are the full feature lifecycle. Both land in the same spine.

## Significant ADRs (skill-referenced)

The `said:` skills refer to STARTER ADRs by descriptive shortname so the skill text stays project-agnostic. This table binds shortname -> this lane's concrete ADR file. Update when a referenced ADR is renamed or renumbered.

| Skill shortname | This project's ADR file | Consumed by |
|---|---|---|
| feature-structure-ADR | `docs/adr/ADR-PY-S03-feature-structure.md` | `/said:impl` |
| service-adapter-ADR | `docs/adr/ADR-PY-S05-dependency-injection.md` | `/said:impl` |
| earn-its-place-ADR | - not yet promoted; the threshold is stated in `docs/adr/README.md` | `/said:review-qa`, `/said:debrief` |

`service-adapter-ADR` companion: `docs/adr/ADR-PY-S06-pure-service-modules.md` defines the external-API wrapper shape; S05 carries the injection/mocking discipline the skills cite (tests wire deps at the composition root through `create_app(...)` overrides, **never** by patching module globals).

A task's `Refs:` line may cite either the shortname or the ADR path - `/said:review-qa` matches both against `docs/qa/feature-qa-checklist.md`, whose `R-GATE-*` rows are the mechanical gates.

## Core Principles
- **Context Efficiency** - Load only what you need
- **KISS** - Simple solutions over complex
- **MVP First** - Working version, then improve
- **Test Everything** - Untested code is broken code
- **Type Safety** - Pydantic at the boundary for runtime validation, mypy strict for compile-time

## Claude Code Reminders
- **Before each implementation step, re-read `## Earned rules` and name the ids you apply.**
- **Context Management**: Start with this guide only, add incrementally
- **File Loading**: Only load files you're actively editing
- **Quality Gates**: Always run `cd server && make pre-commit` before marking complete
- **Commit Policy**: NEVER commit without explicit user request
- **Read First**: Always read files before editing them
- **Diagrams**: Use Mermaid or nested outlines - NEVER ASCII art/pseudographics
- **Markdown**: one line per paragraph; bullets one line each; no hard-wrap; prefer lists over tables - use tables only when necessary

## Task Log Rules (<FEAT>-<NN>.tasks.md)
**CRITICAL: Task logs are append-only historical records.** Authoring discipline + close-of-task review live in `docs/features/template-tasks.md` - canonical source. Read it before writing or closing any task entry.

Critical rules (full set in template-tasks.md):
- **NEVER overwrite or strip detail** from existing entries
- **New tasks get new IDs** appended at the end (no mid-task amendments)
- **`### Fix` = one verification line** + the `Rules applied:` close line + optional one-liners - never `**Files added:**` blocks; files are derivable from `git log --name-only`
- **When updating status**: change only `Status:` line; add/update `### Fix`, optionally `### Deviations` and `### Gotchas`
- **When adding new tasks**: Append new `## <FEAT><NN>-PY-<NN>` sections at the end. Never reorganize or renumber existing tasks.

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
- [ ] Feature / task log updated
- [ ] No merge conflicts

---

**Usage Philosophy**: Start minimal, expand thoughtfully, clean up regularly.

---

## Earned rules (full context in linked ADR)
- **R-PY-01** - Dependency injection: all dependencies flow through the composition root (`main.py` for HTTP, `mcp_server.py` for MCP) -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-02** - Services receive dependencies via constructor injection; routers and tool factories are functions that receive the service -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-03** - Never import a module-level singleton (settings, engine, client) from a feature - always receive it through the composition root -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-04** - HTTP layer: the composition root is `create_app()` in `main.py`; tests build the app with overrides, never by patching globals -> docs/adr/ADR-PY-S05-dependency-injection.md
- **R-PY-05** - MCP layer: the composition root is `mcp_server.py`, where services are created and tools registered -> docs/adr/ADR-PY-S05-dependency-injection.md


<!-- PROJECT-SPECIFIC SECTION - intentionally empty in the said-py starter.
     A consuming app appends its Route Map / Data model / Key Files here
     (one file = template + project section). -->
