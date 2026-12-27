# ADR-PY-S01: Repository Structure

**Date:** 2026-10-20
**Status:** Accepted
**Deciders:** Development Team
**Amended:** 2026-12-14 (said-py 0.3.0: the process is a file `CLAUDE.md` imports)
**Amended:** 2026-12-27 (said-py 0.4.1: the starter ships the import as a TODO that a project replaces at setup; of the said skills only `/said:setup` checks `## Process`)

## Problem

Choose the repository structure for a Python application composed of layers: a server (HTTP API and/or MCP server), its context docs, and optionally stacked layers such as a frontend SPA.

**Context:**
- Single developer / small team environment.
- said-py ships as a **clonable starter** - whatever layout this ADR prescribes is inherited by every downstream project.
- Stacked layers are themselves self-contained templates: a SPA layer must stack onto backends written in any language, not only Python.
- Layers share no code at runtime - the only cross-layer contract is the HTTP API.
- Context budget matters: each layer's `CLAUDE.md` and `docs/` must load independently, without dragging in sibling layers.

## Decision

**Chosen Option:** Multi-repo composition - one repository per layer, co-located as sibling directories inside one working directory.

**Why:** Layers version, test and deploy independently, each carrying its own tooling and context spine. A stacked layer stays droppable onto a backend in any language. A workspace monorepo would force one toolchain root onto both sides and forfeit that.

**What this repository is:** said-py is a **single-layer repository** - `server/` (one deployable app, one `pyproject.toml`, one lockfile) plus `docs/` (its context spine). It is not a monorepo: no workspace root, no shared lockfile, no second package.

## The process is a file the instructions import

The repo's development process (how work is planned, built, checked and closed) is not written into `CLAUDE.md`. It lives in one file, `docs/process-<id>.md`, which `CLAUDE.md` imports from its `## Process` section. The starter ships `docs/process-said.md` and leaves the import line as a TODO, `<!--TODO: @docs/process-<id>.md-->`; a repo built from it writes the live line of the process it runs.

- **The section.** `## Process` names the process in words and holds one live import line, `@docs/process-<id>.md`; the starter ships a TODO in its place, and a project replaces it at setup. It sits after `## Earned rules`.
- **The TODO.** The starter ships the import in an HTML comment, `<!--TODO: @docs/process-<id>.md-->`, and a project replaces it with the live line at setup (`/said:setup --fix`); without a live import `/said:setup` reports a BLOCKER. Claude Code does not expand an import inside a comment. That is a checked fact, not a documented one; the starter's `upgrade/import-off-check.sh` checks it. If the comment ever expands, the import goes in a code span instead (`` `@docs/process-<id>.md` ``), which is documented as not expanded.
- **Changing it.** Write `docs/process-<other>.md`, then point the import line at it and change the section's first line. The old file may stay in the repo, not imported.
- **What a process file holds:**
  - the process id and the skills or agents that run it;
  - where the plan lives;
  - the unit of work and its templates;
  - the path of a unit;
  - who commits, when, and where;
  - what closes a unit;
  - its own rules, in a `## Process rules` section, one line each under an `R-PROCESS-*` id
  - the precedence: Hard constraints, then earned rules, then the process's rules and the QA contract, then conventions and rule files, then the plan, then the specs.
- **What a process file must not hold:**
  - a stack gate (those stay in `CLAUDE.md` and the QA checklist);
  - an earned rule (those stay in `CLAUDE.md`);
  - anything a script parses.
- **What stays in `CLAUDE.md`**, whatever the process: `## Lane` and `## Earned rules`, because the engine's scripts read them there and do not follow imports; the stack's commands, references and gates; and the project part with `## Hard constraints`.
- **The file is the repo's own.** A starter or plugin ships one only as a starting copy; the repo edits it. Of the said skills only `/said:setup` checks `## Process`. `/said:impl`, `/said:said` and `/said:debrief` read the commit rule there when `R-COMMIT-01` points to it, and commit nothing when no process is on. The other skills run on a repo whatever it says.

## Alternatives Considered

| Option | Pros | Cons | Decision |
|---|---|---|---|
| Multi-repo composition (siblings) | Independent versioning and deploy; layers stack onto any backend; per-layer context loads in isolation; imposes nothing on downstream clones | Tooling duplicated per layer; no atomic cross-layer commit; contract types need codegen to stay in sync | **Chosen** |
| Service-oriented monorepo (`server/` + `ui/` under one root with a root Makefile) | Atomic cross-layer commits; one clone; shared tooling | Forces a root onto every downstream project; a Python root cannot own a JS layer's toolchain; pulls AI context toward a shared root | Rejected |
| Git submodules | Pins layer versions; single clone command | Poor day-to-day DX (detached HEADs, easy-to-miss updates); submodule ceremony leaks into every workflow | Rejected |

## Implementation

### Composition Rules

1. **One repo per layer.** Each layer is a complete project: its own `pyproject.toml` (or `package.json`), lockfile, `Makefile`, formatter config, `CLAUDE.md` and `docs/`.
2. **Layers are siblings, not members.** A stacked layer is cloned into a subdirectory of the base repo - never added as a workspace member or a submodule.
3. **No cross-layer imports.** Nothing in a stacked layer reaches into another layer's source. Relative paths never escape a layer root.
4. **The HTTP API is the only cross-layer contract**, described by `server/openapi.json`.
5. **Stacked layer directories are ignored by the base repo.** Add each to the base `.gitignore` so `git status` stays clean.

### Project Layout

The base repo owns the working-directory root; stacked layers live beneath it, untracked.

- `project/` - working directory; the **base repo** root
  - `server/` - application code (this repo's deployable): `src/app/`, `tests/`, `pyproject.toml`, `uv.lock`, `Makefile`
  - `docs/` - AI development context (SAID)
    - `idea.md` - business context (why)
    - `vision.md` - technical architecture (what)
    - `conventions.md` - code patterns (how)
    - `features/` - feature specs + task logs
    - `adr/` - architecture decisions
    - `qa/` - quality-gate definitions
    - `ux/` - the surface-contract registry
    - `working/` - session-specific context
  - `CLAUDE.md` - AI development guide (entry point)
  - `README.md` - project README
  - `web/` - **stacked layer**, separate repo, gitignored here (optional)

### Layer-Specific Additions

When the **HTTP** layer is active, `server/src/app/` carries:
- `main.py` - composition root (`create_app()`, FastAPI)
- `features/<name>/` - `api.py`, `service.py`, `schema.py`, `models.py` (storage), tests under `server/tests/features/<name>/`
- `lib/` - domain-agnostic utilities
- `middleware/` - ASGI / FastAPI middleware

When the **MCP** layer is active, `server/src/app/` carries:
- `mcp_server.py` - composition root (`MCPServer`, stdio)
- `features/<name>/` - `tools.py` beside the same `service.py` and `schema.py`

### The Contract Seam

Multi-repo means the server's types are not importable by a stacked layer. The seam is generated, not hand-mirrored:

1. The server owns the contract - Pydantic schemas are the single source of truth.
2. FastAPI emits `server/openapi.json` from those schemas (`make openapi`).
3. A stacked layer generates its request/response types from that file - it never retypes them by hand.

**Ordering for a breaking API change:** land the server change and regenerate `openapi.json` first, then update the stacked layer against the new contract. There is no atomic cross-layer commit; the contract file is the handoff.

**Starter status:** the starter ships the seam but not the codegen wiring. Wire step 3 in the consuming project.

### Documentation Ownership

- **ADRs** -> `docs/adr/` - base-repo (server) architectural decisions
- **Feature specs** -> `docs/features/` - feature descriptions and acceptance criteria
- **Conventions** -> `docs/conventions.md` - server coding patterns
- **Vision, idea** -> `docs/` - project-level context

**Stacked layers** are fully self-contained with their own `CLAUDE.md`, `docs/adr/`, `docs/conventions.md`, `docs/features/`. The base repo does not document layer specifics.

**Context loading rule:** server work -> load `CLAUDE.md` + `docs/`. Stacked-layer work -> `cd <layer>/` and load that layer's `CLAUDE.md`. Never duplicate content between base and stacked layers.

### Action Items

- [x] Structure the base repo as a single layer - `server/` + `docs/`
- [x] Set up the context system in `docs/`
- [x] Create `CLAUDE.md` as the AI development entry point
- [ ] Add stacked layer directories to the base `.gitignore` when a layer is stacked
- [ ] Wire OpenAPI codegen across the contract seam in consuming projects

## Consequences

**Positive:**
- Layers version, test and deploy independently.
- A stacked layer drops onto any backend, Python or not.
- Each layer's context spine loads on its own, keeping the AI working set small.
- No workspace tooling is imposed on downstream clones of this starter.

**Negative:**
- Tooling is duplicated per layer and can drift.
- No atomic cross-layer commit - an API change spans two repos and must be ordered.
- Contract types are duplicated unless codegen is wired; the Contract Seam section is the mitigation, unwired in the starter.

**Monitoring:**
- No import crosses a layer boundary.
- `server/openapi.json` is regenerated whenever routes or schemas change.
- Each layer's quality gates run green from its own directory, with no root-level orchestration.

## Related

**ADRs:** ADR-PY-S02 (stack choices), ADR-PY-S03 (feature structure within a layer)
