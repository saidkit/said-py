# Changelog - said-py

The releases of this Python SAID starter, newest first. A cloned project records which release it is based on
in its `## Lane` block (`SAID.version:`, the line under `SAID.lane:`); this file says what each release is.
Versions follow [semver](https://semver.org/).

## said-py@0.2.0 - 2026-11-22

- The `## Lane` block is stamped `said@0.28.0`.
- The SAID phases are named Scope, Act, Inspect, Debrief in the workflow section; the numbered phases are gone.

## said-py@0.1.1 - 2026-11-04

- The `## Lane` block is stamped `said@0.26.0`: the lane passes the said upgrade checks up to that release.

## said-py@0.1.0 - 2026-10-21

Initial versioned release of the **said-py** Python SAID starter, shaped for the `said` plugin **0.22.1**
(the engine generation whose lane contract this release satisfies; README carries it as the floor).

- The `ADR-PY-S01..S05` spine (repository structure, Python project setup, feature structure, pure service
  modules, dependency injection).
- The `server/` core: FastAPI + Pydantic v2 + SQLAlchemy 2 async, a feature-based layout under
  `server/src/app/features/` with an HTTP layer (`main.py`, `create_app()`) and an MCP layer
  (`mcp_server.py`, `build_server()`, the official `mcp` SDK 2.x) over one service per feature; `health/`
  (dual layer) and `auth/` (JWT + bcrypt) as the examples; uv lockfile, Python 3.12 floor, one typechecker
  (mypy `--strict`), ruff, pytest with a coverage floor; Dockerfile + docker-compose.
- The `docs/` context spine (conventions, ADRs, feature spec and task-log templates) and the append-only
  task-log discipline.
- The full SAID lane shape of this engine generation, in the starter's own terms:
  - a keyed `## Lane` block with `SAID.version:` as its second line, `SAID.mounts: [server/]`, the id shape
    `<FEAT><NN>-PY-<NN>`, `SAID.surface: api` + `SAID.reviewers: [api-schema]`, `SAID.commands` naming the
    `make pre-commit` bundle and `SAID.profile: code`;
  - the `docs/ux/feature-ux-rules.md` surface-contract registry, one `SC-HEADER` section per surface (`api`,
    `mcp`), each ending in a recipe-form Checker (`api-schema` over an HTTP capture, `mcp` over a process
    spawn, both recomputed by `make test`), plus `docs/ux/README.md` for the roll-time surface pick;
  - the `docs/qa/feature-qa-checklist.md` gate rows (`R-GATE-FORMAT`, `LINT`, `TYPECHECK`, `TEST`, `RULES`)
    with their `verify:` commands and a proof-of-load sentinel;
  - a per-feature `**Surface:**` field in the spec template;
  - the `## Earned rules` contract (`R-PY-01..05`, dependency injection through the two composition roots)
    with the `Rules applied:` close line and the `## Significant ADRs` table;
  - the operator-question hold vocabulary in the task-log template (`Blocked-on question`, `## Lifted holds`).
