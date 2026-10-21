# Feature QA Checklist (non-UX) - said-py

<!-- SC-HEADER: feature-qa-checklist, surface=api, token QAC-PY-G1, 5 checks
     Proof-of-load sentinel. `said:review-ux` and `said:review-qa` LOAD this file WHOLE
     and echo `QAC-PY-G1, 5 checks` before running a row; count is the number of
     `## R-GATE-*` entries below. No token/count echoed -> the consumer HALTs. -->

> The non-UX quality contract: project-wide gates expressed as `R-GATE-*` rules, consumed by
> `/said:review-qa` at task close and bundled by `make pre-commit`. The surface contract (endpoints, tools)
> lives in [`../ux/feature-ux-rules.md`](../ux/feature-ux-rules.md), not here.
>
> **This file is the only place gate `verify:` actions live.** `CLAUDE.md` names the chain
> (`SAID.commands: cd server && make pre-commit`) and links here; it never inlines a command.

## How rules are organized

Each rule carries these fields:

- **id** - stable handle the QA report / commits / `Refs:` lines cite (`R-GATE-TEST`, ...).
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

`make pre-commit` is the task-close bundle and the CI step; `R-GATE-RULES` is checked by `/said:review-qa`
on the closing task, not by `make`.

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

## R-GATE-RULES - The close line proves its rules

- **source:** `CLAUDE.md` `## Earned rules` and [ADR-PY-S05](../adr/ADR-PY-S05-dependency-injection.md)
- **tier:** `pre-commit`
- **applies-to:** `any`
- **summary:** the closing task's `### Fix` ends with `Rules applied: <R-ids | none> (block: N)`, N equal to the
  lane's `## Earned rules` count, every cited id present in that section.
- **verify:**
  ```bash
  grep -nE '^Rules applied: (none|R-[A-Z]+-[A-Z0-9-]+(, R-[A-Z]+-[A-Z0-9-]+)*) \(block: [0-9]+\)$' docs/features/<id>.tasks.md
  ```
  One hit per closed task; `/said:review-qa` runs the bundled `earned-rules.py check` on the same line and
  its first word must read `PASS`.

---

## Enforcement

Awareness is in `CLAUDE.md` (the `SAID.commands:` chain and the `R-PY-*` rules). Enforcement is mechanical:

- **`make pre-commit`** - the bundle above, run at every task close and as the single CI step.
- **`/said:review-qa`** - reads this file at task close and runs each applicable rule's `verify:`.
- **`/said:accept`** - runs the reviewer gate for the lane's declared surface Checker.

## When a gate cannot run

A gate with nothing to act on (no test yet) is **reported, never silently skipped**: the task's `### Fix`
names the gate and why it could not run. "Vacuous pass" and "pass" are different claims, and a task log that
conflates them is a defect.
