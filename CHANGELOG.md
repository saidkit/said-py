# Changelog - said-py

The releases of this Python SAID starter, newest first. A cloned project records which release it is based on
in its `## Lane` block (`SAID.starter:`, beside `SAID.version:` for the said plugin); this file says what each release is.
Versions follow [semver](https://semver.org/).

## said-py@0.3.1 - 2026-12-17

Playbook: `upgrade/said-py-0.3.1.md` (rollout `said-py-0.3.1`).

- `docs/conventions.md`: the sentence "No commits without an explicit request." is removed; it contradicted the process's rule `R-PROCESS-COMMIT`, which the `R-COMMIT-01` line of `CLAUDE.md` names. A lane removes its own copy of the sentence.
- `upgrade/said-py-0.3.1.md`: the playbook for a lane on 0.3.0, checks C1-C2; C1 also checks that the file the `R-COMMIT-01` line links exists.

## said-py@0.3.0 - 2026-12-14

Playbook: `upgrade/said-py-0.3.0.md` (rollout `said-py-0.3.0`).

- ADR-PY-S01, a new section "The process is a file the instructions import": the repo's process lives in `docs/process-<id>.md`, imported by the one live line of a `## Process` section after `## Earned rules`; it says what a process file holds and must not hold, and what stays in `CLAUDE.md` whatever the process.
- `CLAUDE.md`: `## Workflow Process`, `## SAID workflow` and `## Task Log Rules` move to `docs/process-said.md`, the starter's default process; the feature rows of Implementation References, Context Loading and the Navigation Map, the task-log line of Quality Gates and the commit-policy reminder are removed, and the process's new `## Feature organization` section says what the feature rows said; a `## Process` section holds its import, which the starter ships as the TODO comment `<!--TODO: @docs/process-<id>.md-->` for the repo to fill, and a `## Hard constraints` section is added to the project part.
- ADR-PY-S07, the release procedure (new): the tag `said-py-v<semver>`, the landing branch, who pushes, when a release is done, and the steps; `CLAUDE.md` names it in a new `R-RELEASE-01` line. The ADR index lists it.
- The commit policy changes: the session commits each task to the feature branch when it closes green, the default branch moves only by a release; the process states it as its rule `R-PROCESS-COMMIT`, in its new `## Process rules` section, beside `R-PROCESS-UNIT` (the unit of work, § Feature organization) and `R-PROCESS-DONE` (before a task is marked complete, its spec and task log are updated, the former gate line "Feature / task log updated"); `CLAUDE.md` does not copy them, and the engine's scripts do not read them. `CLAUDE.md` § Earned rules names the commit policy in an `R-COMMIT-01` line that points to `R-PROCESS-COMMIT`; a project overrides the policy by rewriting that line. The per-change loop drops its step "Wait - Get approval before coding". The Act and Inspect lines of the process say when each gate runs: `/said:review-ux` at each task's close, the Inspect gates once every task is Done.
- `server/Makefile`: `make test-one K=<expr>` re-runs the matching tests without coverage; a filter that matches nothing fails.
- `upgrade/import-off-check.sh`: checks on a signed-in Claude Code that the live import expands and its off forms (an HTML comment, a code span) do not; it exits non-zero when either fails, the live control included; run before each release (ADR-PY-S07).
- `upgrade/said-py-0.3.0.md`: the playbook for a lane on 0.2.0, checks C1-C5.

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
