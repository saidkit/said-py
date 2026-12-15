# ADR-PY-S07: The release procedure

**Date:** 2026-12-14
**Status:** Accepted
**Tier:** STARTER ADR, provided by the starter

## Problem

A release that stops at the tag, or lands on a feature branch and never on the default branch, looks done to the session that made it and is not on the remote anyone pulls from. A session releasing a repo needs one place that says how this repo releases: the tag, the branch it lands on, who pushes, and when the release counts as done. The lane's `CLAUDE.md` names this record in its `R-RELEASE-01` line, a pointer only; this record holds the procedure.

## Decision

1. **Four facts.** Every release of this repo states:
   - **The tag shape:** `<name>-v<semver>`, the `<name>` declared in `## This lane`.
   - **The landing branch:** the repo's default branch. A release made on a feature branch is not released until the default branch holds its commit.
   - **Who pushes:** declared in `## This lane`. A session that may not push stops before the push and names it.
   - **Done:** a git fact that names the remote. The session's part ends with the local default branch holding the release commit and its tag. The release is done only when both are on the remote default branch. A report written before then says the push is owed, never that the release is done.
2. **The steps.** In order, from the branch the release was built on:
   1. The stamp and the head entry of `CHANGELOG.md` for the new version, each as `ADR-PY-S04` items 1 and 2 state them.
   1a. The head entry names every change the release ships: each path the diff since the last release tag changes under `server/`, `docs/adr/`, `docs/qa/`, `docs/ux/`, `docs/features/` (its templates and README), `docs/process-*.md` or `upgrade/` is covered by a line of the entry, or the release stops and the entry is fixed first.
   2. The checks pass on the tree that becomes the release commit: the quality gate `cd server && make pre-commit`, and, where the repo ships `upgrade/import-off-check.sh`, that script on a signed-in Claude Code (it exits 0 only when the live import expands and the off forms do not).
   3. One release commit with the subject `release: <name> <semver>`, holding the stamp and the head entry.
   4. The tag, by the shape above, on that commit.
   5. The default branch moved to the tagged commit by fast-forward only. A default branch that cannot fast-forward is a stop: the session reports it and never merges or rebases on its own.
   6. The report: the tag, the commit, the default branch holding it, and the push owed or made.
3. **No step elsewhere.** The release steps live here only. A lane's `CLAUDE.md` holds the pointer line, a feature's task log holds the run of the steps, neither restates them.

### Lane copies

A project that copies this ADR keeps its body verbatim, replaces the `## This lane` section below with its own, and holds there its tag shape, its default branch, who pushes, and any release rule of its own setting (a rule that a release names its roll, a branch the host shows). The `R-RELEASE-01` line of its `CLAUDE.md` links its copy.

## Consequences

**Positive:** a release session finds the procedure from one rule id; a release is reported done only when it is on the remote default branch; a feature branch never carries an unlanded release silently.
**Negative:** the push stays a separate act; until it happens the report reads "owed", and the default branch on the remote lags the local one.
**Monitoring:** `git tag --points-at <default-branch>` on the remote shows the release tag; a release tag that is not an ancestor of the remote default branch is a release left unlanded.

## Related

**ADRs:** `ADR-PY-S04` (the stamp and the release history this procedure writes), `ADR-PY-S01` (the repository layout a release ships), `ADR-PY-S02` (the toolchain the quality gate runs).

## This lane

- **Tag shape:** `said-py-v<semver>`.
- **Landing branch:** `main`.
- **Who pushes:** declared by the project that uses this starter; a session states the push as owed.
