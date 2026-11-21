# <FEAT><NN>-PY-<NN> Task Log: [Feature Name]

<!-- Legend for the heading above and the stencils below:
       <FEAT>, <NN>  - placeholders (filled per project / task; task counter is 2-digit, zero-padded)
       PY            - literal: this project's app-segment vocab token
     Skills read these stencils to learn the project's vocab.
     Change `PY` here to change task-ID vocab project-wide. -->

**CRITICAL: This file is an append-only historical record.**

- Never overwrite or strip detail from existing task entries
- When updating task status: change only `Status:` line; add/update `### Fix`, optionally `### Deviations` and `### Gotchas`
- **Pre-commit amendment carve-out**: task entries not yet referenced in any commit (`git log --all --grep <task-id>` empty) MAY be amended in place - extend Approach, Acceptance, add `### Deviations` note documenting the late fold-in. Never delete prior detail. Once a commit references the task-id, append-only is strict.
- Keep all detail: decisions, trade-offs, lessons learned

## Authoring discipline (read before writing or closing tasks)

**Working folder vs task body.** `docs/working/<feature-id>/` is operator workspace - handoff drafts, scope refinements, wire-probe captures, transient authoring. Skills may read/write there as input/output across phases; task body MUST NOT cite working-folder paths in `Refs:` / `Reading list` / `### Fix`. Task body cites only durable artifacts: ADR / feature-spec / committed code.

**What goes here:** episodes - Problem / Approach / Reading list / Acceptance, then Fix / Deviations? / Gotchas? at close. Section order is canonical - don't reorder.

**What does NOT go here:**
- Forward-looking rules (`must`, `always`, `never`, `frozen`, `convention`, `spec change`). -> ADR. Leave only a `Refs:` pointer in the task.
- References to `docs/working/<feature-id>/` paths in `Refs:` / `Reading list` / `### Fix`.
- `**Files added:**` / `**Files modified:**` blocks in `### Fix`. Files are derivable from `git log --name-only`.
- TDD red-green narratives. -> tests are the source of truth.
- Mid-task amendments (`Follow-up`, `Fix (post-review #2)`, `Re-attempt plan`). -> new task IDs, appended at the end of the file.
- Sentences that repeat content from a referenced ADR/spec instead of pointing at it. -> `Refs:` and a one-line cite, not a paraphrase.
- "Alternatives considered" entries for options no reasonable reader would have picked.
- Historical narration of how the task evolved. -> git log + commit messages are canonical for sequencing.
- Cosmetic Deviations (sub-30-min friction, no downstream impact). -> drop entirely.
- Gotchas visible from the diff, test names, or commit message alone.

**Operator questions (holds).** A task that depends on a question only the operator can answer carries the field `**Blocked-on question:** <id>` (a peer of Status / Priority / Refs, never a `###` section). It is not built until a line in this file's `## Lifted holds` section lifts it: `- <id> lifted-by: user@WR-<seconds> -- "<verbatim quote>" -- <date>`, citing the operator's answer as a ruling recorded in `docs/working/<feature-id>/rulings.md`. A task with no such dependency carries no field.

**Close-of-task review** (run before changing Status to Done):

1. **Leak scan.** Any sentence reading as a forward-looking rule? Move that content to the relevant ADR. Leave only a `Refs:` pointer in the task.
2. **Gotcha harvest.** List anything non-obvious learned during implementation that wasn't in Approach. Drop any bullet visible from the diff / test names / commit message alone.
3. **Deviation check.** Did the implementation depart from Approach? If yes, write `### Deviations` as `Plan: X / Actual: Y / Reason: Z`. Drop cosmetic deviations.
4. **Fill `### Fix`** as a single verification line (`Tests N -> M; typecheck + lint clean.`) plus the close line `Rules applied: <R-ids | none> (block: N)` naming the `## Earned rules` ids applied (N = the rule count), plus optional one-line pointers to spec edits. No file enumeration.
5. **Bloat scan.** Re-read the entry as someone who only has the linked ADR/spec + the diff + git log. Cut every sentence that doesn't add information beyond those sources. Target the verbosity of the lightest entries in this file's recent history.

Report what moved, was added, or was cut before saving.

**Depth varies by task type:** planned tasks fill all five mandatory sections (Problem / Approach / Reading list / Acceptance / Fix); ad-hoc tasks (bug fixes, small follow-ups) may carry only Problem + Fix + Gotchas.

**`Refs:` discipline.** Mandatory when the task creates or edits an ADR / feature-spec - list all touched paths there. Empty otherwise.

**`Covers:` discipline.** One line right after `**Refs:**`, written when the task is authored (`/said:architect` or `/said:add-task`): the ids the task discharges, separated by `, ` (a ruling `WR-<seconds>`, a todo or backlog entry `@<ms>`, a UX rule `<rules-file>#<rule-id>`, a source anchor `<file>#<heading-id>` where the heading id is the heading's slug), or `none`. Never a bare `R-` id: applied earned rules go in the `Rules applied` line of `### Fix`. `/said:review-qa` reads every cited id and fails one that is stale.

**Feature close.** When the last task is Done, Inspect runs `/said:review-feature` first (it spawns the `said:feature-reviewer` agent, which reads the feature's sources, the spec and every task's `Covers:` ids against the build, one row per source item), then `/said:review-qa` and `/said:accept`. `/said:debrief` then appends the `## Debrief close` footer: its heading and one line; the account lives in `docs/working/<feature-id>/debrief.md`, never in this log.

---

## Summary Table

| Task | Title | Status |
|---|---|---|
| <FEAT><NN>-PY-01 | [Short title] | Todo / Done / Backlog / Canceled |

---

## <FEAT><NN>-PY-01: [Task Title]

**Status:** (Todo | Done | Canceled | Backlog) (YYYY-MM-DD)
**Priority:** (High | Medium | Low)
**Refs:** (ADR / feature-spec paths the task created or edited; mandatory when the task touches any, otherwise empty)
**Covers:** (the ids this task discharges, separated by `, `, or `none`)

### Problem
[What needs to be solved? Include context - why is this an issue? For bugs, add a `### Root cause` subsection.]

### Approach
[What to build, not how. Include alternatives considered and why this was chosen. Frozen at architect close - if implementation departs from this, log under Deviations.]

### Reading list
[Files / ADRs / specs an implementer must load before starting this task. Often short - the feature spec's `## Context to load` already covers most.]

### Acceptance
[How "done" is judged - observable outcomes, not implementation steps. End with `- [ ] Quality gates green (R-GATE-TEST, R-GATE-TYPECHECK, R-GATE-LINT, R-GATE-FORMAT)`.]

### Fix
<!-- Filled at close. Single verification line, then the close line. Example:
  Tests 142 -> 145 (3 cases - X / Y / Z); typecheck + lint clean.
  Rules applied: R-PY-01, R-PY-04 (block: 5)
Plus optional one-liners for spec edits. No file enumeration (git is canonical). No test-output dumps. -->

### Deviations
<!-- Optional. Only if implementation departed from Approach. Plan / Actual / Reason. -->

### Gotchas
<!-- Optional. Non-obvious things learned during implementation. Bullets. -->

### Out of scope
<!-- Optional. What was decided to skip during work on this task. -->

---------------------------------------

## Debrief close (YYYY-MM-DD)
<!-- Written by /said:debrief: the heading and one line, `- Close <n>: <first close, <count> tasks | reopen of <task ids>>; account in debrief.md, Close <n>`. A task closed below the last footer is a reopen, closed by the next footer. -->

## Lifted holds
<!-- One line per lifted `Blocked-on question` marker; see Authoring discipline. Empty until a hold is lifted. -->
