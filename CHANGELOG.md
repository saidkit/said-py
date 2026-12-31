# Changelog - said-py

The releases of this Python SAID starter, newest first. A cloned project records which release it is based on
in its `## Lane` block (`SAID.starter:`, beside `SAID.version:` for the said plugin); this file says what each release is.
Versions follow [semver](https://semver.org/).

## said-py@0.6.0 - 2026-12-31

Playbook: `upgrade/said-py-0.6.0.md` (rollout `said-py-0.6.0`). It needs said 1.6.0 or later. A lane whose own records carry the starter's name renames them; said 1.6.0 blocks it until then.

- `CLAUDE.md`: `SAID.adr-prefix: ADR-<LANE>-*`; the lines on where records lie name the two kinds apart.
- `docs/adr/README.md`, `docs/adr/template.md`: the starter's records (`ADR-PY-S<NN>`) and the lane's own (`ADR-<LANE>-<NNN>`) are told apart.
- `docs/features/template.md`, `template-tasks.md`: `<LANE>` stands where the starter's name stood.
- `docs/features/template.md`: a requirement carries the line `Breaks when:`, with what a person sees when it does not hold. Said 1.4.6 and later write it.
- `docs/qa/feature-qa-checklist.md`: no skill starts the surface Checker.
- `upgrade/said-py-0.6.0.md` (new): the walk that renames a project's own records, checks C1 to C6.

## said-py@0.5.0 - 2026-12-29

Playbook: `upgrade/said-py-0.5.0.md` (rollout `said-py-0.5.0`). It needs said 1.3.0 or later.

- `docs/features/template.md` and `template-tasks.md`: a requirement has a full id, `REQ-<feature>-<NN>-<two to five words>`, where they showed `R1`. A feature opened under `R<n>` is finished under `R<n>`.
- `upgrade/said-py-0.5.0.md` (new): the playbook for a lane on 0.4.1, checks C1 and C2.

## said-py@0.4.1 - 2026-12-27

Playbook: `upgrade/said-py-0.4.1.md` (rollout `said-py-0.4.1`). It needs said 1.0.1 or later; walk the plugin's own playbook `said-1.0.1` first.

- `CLAUDE.md`: the comment under `## Process` no longer offers to switch the process off. The starter still ships the import as a TODO; a project replaces it with the live line at setup (`/said:setup --fix`). Until then `/said:setup` reports a BLOCKER, in a fresh copy of this starter too.
- `CLAUDE.md`: `SAID.version: said@1.0.1`.
- `README.md`: the `process-<id>.md` line says that a project replaces the shipped TODO at setup, and no longer offers to switch the process off.
- `README.md`: "After cloning" has a step that switches the process on; the kit requires said 1.0.1.
- ADR-PY-S01: `## Process` holds one live import line, no longer "at most one"; the item on switching the process off is now about the TODO the starter ships. Of the said skills only `/said:setup` checks the section; `/said:impl`, `/said:said` and `/said:debrief` read the commit rule there when `R-COMMIT-01` points to it, and commit nothing when no process is on.
- `upgrade/said-py-0.4.1.md`: the playbook for a lane on 0.4.0, checks C1-C4. A lane that runs a process takes the changed words; a lane with no live import adds the line.
- The playbook 0.3.0 stays as released. Where it says that a lane can switch its process off, or that no said skill reads `## Process`, this release replaces it.
- Nothing under `server/` changed.

## said-py@0.4.0 - 2026-12-26

Playbook: `upgrade/said-py-0.4.0.md` (rollout `said-py-0.4.0`). Needs the said plugin 1.0.0 or later.

- `docs/features/template.md`: the short spec: Purpose, Non-goals, Sources, and Requirements, each with its acceptance lines; `**Surface:**` is written only where a feature differs from the lane's. The older sections are gone; the endpoint, MCP tool, storage and external API prompts are now hints under Requirements.
- `docs/features/template-tasks.md`: the short task: an outcome title, Status, Covers, Why, Decisions, Acceptance, then `### Fix` and `### Notes` at the close. `Priority`, `Refs`, Problem, Approach, Reading list, Deviations, Gotchas, Out of scope, the summary table and the `Rules applied:` line are gone; entries already written stay as they are. A task held on the operator's question carries the question with its options and may be built ahead; an answer lifts only the question it names. The close heading stands in a comment: a log copied from the template no longer shows as closed.
- `docs/features/README.md`: the `/said:add-task` line shows `[bug] [lane=<LANE>]`, with no priority; the gates line no longer says that a task cites them.
- `docs/process-said.md`, the same file in every SAID starter: a closing task writes its own log entry, and the spec is made true at the debrief; a held task built ahead is committed when its checks pass and again at its close; tests may be written before or after the code, each able to fail; `/said:review-ux` runs once a feature, before `/said:review-qa`, and at a task's close only where the task asks for it; `/said:review-qa` runs the checklist rows that name a command; the debrief is short.
- `docs/qa/feature-qa-checklist.md`: the gate `R-GATE-RULES` is removed. It asked for a `Rules applied:` line that no task has any more and for a script the plugin no longer ships. Four gates remain, the four `make pre-commit` runs; the header's token is `QAC-PY-G2`. The file says when `/said:review-qa` runs, once a feature.
- `docs/adr/ADR-PY-S04-versions-and-upgrades.md`: the stamp rule is stated in words, where it named a record that only the plugin's own repo holds.
- `CLAUDE.md`: the `earn-its-place-ADR` row no longer names `/said:debrief`; the sentence on `Refs:` lines gives way to where the mechanical gates run. `SAID.version:` is said@1.0.0.
- `docs/ux/feature-ux-rules.md`, `docs/ux/README.md`: a missing token or count is a remark, not a HALT.
- `README.md`: the kit requires said 1.0.0; the checklist line says what the gates are.
- `upgrade/said-py-0.4.0.md` (new): the playbook for a lane on 0.3.1, checks C1-C5.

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
