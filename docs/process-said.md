# Process: said
The `said:` plugin's skills drive each feature through Scope, Act, Inspect and Debrief over the `docs/` spine. This file is a pluggable process definition: the starter ships it as the default, and the repo owner can replace it with another `docs/process-<id>.md` in `CLAUDE.md` § Process.

## The process in brief
- **Who runs it:** the `said:` skills (below), invoked by the principal.
- **Where the plan lives:** `docs/backlog.md` (written through `/said:backlog`) and each feature's task log `docs/features/*.tasks.md`.
- **The unit of work:** a task entry in the feature's task log; templates in `docs/features/` (`template.md`, `template-tasks.md`).
- **The path of a unit:** the SAID workflow and the per-change loop below.
- **Who commits, when, where:** process rule `R-PROCESS-COMMIT` below.
- **What closes a unit:** `/said:review-feature`, `/said:review-qa` and `/said:accept` passing, then the feature's `/said:debrief`.
- **Its own rules:** § Process rules below; earned rules stay in `CLAUDE.md` § Earned rules.
- **Precedence:** `CLAUDE.md` § Hard constraints, then § Earned rules, then this process's rules and the QA contract, then `docs/conventions.md` and rule files, then the plan, then the specs.

## Process rules
- **R-PROCESS-UNIT** - The unit of work is a task of a feature; how a feature is organized -> § Feature organization
- **R-PROCESS-DONE** - Before marking a task complete (after Quality Gates passed): update Feature (`docs/features/<id>.md`) and Task Log (`docs/features/<id>.tasks.md`) with done items.
- **R-PROCESS-COMMIT** - The session commits on the feature's branch, once per task: a task that closes green (`Status: Done`, the quality gate passing) is committed right after its close, before the next task starts. The default branch moves only by a release (`R-RELEASE-01` rule). Pushing is the principal's job.

## Workflow Process (the per-change loop)
1. **Analyze** - Understand the task (load minimal context)
2. **Plan** - Propose implementation (add relevant context)
3. **Implement** - Follow `docs/conventions.md`
4. **Test** - Verify functionality
5. **Update** - Update feature progress
6. **Commit** - Commit the task to the feature branch once it closes green

## SAID workflow - the `said:` plugin
This template is the **context spine** (`docs/conventions.md`, `docs/adr/`, `docs/features/`, `docs/working/`); the **`said:` plugin** drives the phases *over* that spine. Each command reads/writes the specific part of the context - invoke the phase you're in.

- **Triage** (find where a bug/behavior lives) -> `/said:triage`
- **Scope** -> `/said:scope-refine` (from a handoff / current branch) or `/said:scope-grill` (ideate a thin idea) -> writes `docs/working/<feature>/scope.md`
- **Act** -> `/said:architect` the spec + task log, `/said:add-task` for new tasks mid-flight; then `/said:impl` drives each task `Todo -> Done` under TDD, and its close runs the quality gate and `/said:review-ux` (the surface Checker the lane's `SAID.reviewers:` names) before the task is marked Done
- **Inspect** -> once every task is Done, over the whole feature: `/said:review-feature` (the sources read against the build), then `/said:review-qa` (the full gate recompute + `### Fix` integrity), then `/said:accept` (acceptance-criteria contract)
- **Debrief** -> `/said:debrief` (feature retro; backport lessons into `docs/adr/` + `docs/conventions.md`)

The **Workflow Process** above is the lightweight per-change loop; the `said:` phases are the full feature lifecycle. Both land in the same spine.

## Feature organization
- **A feature** is two files: its spec `docs/features/<id>.md` and its append-only task log `docs/features/<id>.tasks.md`.
- **A new feature** starts from `docs/features/template.md` and `template-tasks.md`.
- **Before work on a feature** read `docs/conventions.md` and the feature's spec in `docs/features/<id>.md`.

## Task Log Rules
Task Log is managed in `docs/features/<id>.tasks.md` files per each feature.
**CRITICAL: Task logs are append-only historical records.** Authoring discipline + close-of-task review live in `docs/features/template-tasks.md` - canonical source. Read it before writing or closing any task entry.

Critical rules (full set in template-tasks.md):
- **NEVER overwrite or strip detail** from existing entries
- **New tasks get new IDs** appended at the end (no mid-task amendments)
- **`### Fix` = one verification line** + the `Rules applied:` close line + optional one-liners - never `**Files added:**` blocks; files are derivable from `git log --name-only`
- **When updating status**: change only `Status:` line; add/update `### Fix`, optionally `### Deviations` and `### Gotchas`
- **When adding new tasks**: Append new `## <TASK.ID>` sections at the end, in "SAID.id-shape" format. Never reorganize or renumber existing tasks.
