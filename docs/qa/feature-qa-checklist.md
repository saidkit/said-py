# Feature QA Checklist (non-UX) - said-py

<!-- SC-HEADER: feature-qa-checklist, surface=api, token QAC-PY-G2, 4 checks
     Proof-of-load sentinel. `said:review-qa` LOADs this file WHOLE
     and echoes `QAC-PY-G2, 4 checks` before reasoning over it; count is the number of
     `## R-GATE-*` entries below. A missing token or count is a remark. -->

> The non-UX quality contract: project-wide gates expressed as `R-GATE-*` rules, bundled by
> `make pre-commit`, which runs at each task's close and once a feature in `/said:review-qa`.
> The surface contract (endpoints, tools)
> lives in [`../ux/feature-ux-rules.md`](../ux/feature-ux-rules.md), not here.
>
> **This file is the only place gate `verify:` actions live.** `CLAUDE.md` names the chain
> (`SAID.commands: cd server && make pre-commit`) and links here; it never inlines a command.

## How rules are organized

Each rule carries these fields:

- **id** - stable handle the QA report and commits cite (`R-GATE-TEST`, ...).
- **source** - canonical source (ADR file or runtime convention).
- **tier** - when it runs: `pre-commit` (seconds) or `ci` (minutes).
- **applies-to** - which task shapes the rule fires for. `any` fires on every task.
- **summary** - one-line statement.
- **verify** - the concrete action, run from `server/`.

## Command resolution

Gate `verify:` actions invoke **`make <target>`** inside `server/`. The resolution chain is
**`CLAUDE.md` -> `Makefile` -> `uv run <tool>`**: `make` is the stable verb, the `Makefile` maps it to the
`uv run` invocation (the ground-truth tier). Never inline a raw `uv run ruff ...` into a doc, a task entry, or
CI - it duplicates ground truth in a place that will drift.

## Bundle

```bash
cd server && make pre-commit   # R-GATE-FORMAT -> R-GATE-LINT -> R-GATE-TYPECHECK -> R-GATE-TEST
```

`make pre-commit` is the task-close bundle and the CI step.

---

## R-GATE-FORMAT - Formatting clean

- **source:** runtime convention (`Makefile` `format-check` -> `ruff format --check`)
- **tier:** `pre-commit`
- **applies-to:** `any`
- **summary:** Python sources match the `ruff` formatter configuration in `pyproject.toml`.
- **verify:**
  ```bash
  cd server && make format-check
  ```
  Exit 0. `make format` rewrites in place.

## R-GATE-LINT - Lint clean

- **source:** runtime convention (`Makefile` `lint` -> `ruff check`)
- **tier:** `pre-commit`
- **applies-to:** `any`
- **summary:** `ruff check` reports no violations under the rule set `pyproject.toml` selects.
- **verify:**
  ```bash
  cd server && make lint
  ```
  Exit 0.

## R-GATE-TYPECHECK - Types clean under strict mypy

- **source:** [ADR-PY-S02](../adr/ADR-PY-S02-python-project-setup.md) (one typechecker, strict)
- **tier:** `pre-commit`
- **applies-to:** `any`
- **summary:** `mypy --strict` over `src/app` reports no errors; there is no second typechecker config.
- **verify:**
  ```bash
  cd server && make typecheck && test ! -e pyrightconfig.json
  ```
  Exit 0.

## R-GATE-TEST - Tests pass

- **source:** runtime convention (`Makefile` `test` -> `pytest` with the coverage floor from `pyproject.toml`)
- **tier:** `pre-commit`
- **applies-to:** `any` (skip only when the project has no test yet - say so explicitly in `### Fix`)
- **summary:** the pytest suite passes at or above the coverage floor; the count moved in the expected
  direction.
- **verify:**
  ```bash
  cd server && make test
  ```
  Exit 0. Record the before -> after count in the task's `### Fix` line.

---

## Enforcement

Awareness is in `CLAUDE.md` (the `SAID.commands:` chain and the `R-PY-*` rules). Enforcement is mechanical:

- **`make pre-commit`** - the bundle above, run at every task close and as the single CI step.
- **`/said:review-qa`** - once a feature, at Inspect, runs the lane's `SAID.commands:`, the same bundle. It runs
  single rows only from a table with a `command` column; this file has none, so no gate runs twice.
- **The lane's surface Checker** - no skill starts it; the operator may run it by hand.

## When a gate cannot run

A gate with nothing to act on (no test yet) is **reported, never silently skipped**: the task's `### Fix`
names the gate and why it could not run. "Vacuous pass" and "pass" are different claims, and a task log that
conflates them is a defect.
