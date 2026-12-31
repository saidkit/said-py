# <FEAT><NN>-<LANE>-<NN> Task Log: [Feature Name]

<!-- Legend for the heading above and the stencils below:
       <FEAT>, <NN>  - placeholders (filled per project / task; task counter is 2-digit, zero-padded)
       <LANE>        - the id of this lane: what it is in its project (`WEB`, `BE`, `APP`), never the starter's name.
                       It keeps the tasks of one feature apart when several lanes work on it.
     Skills read these stencils to learn the project's vocab. A project writes its lane's id for `<LANE>`, the
     same one in `SAID.id-shape:`, `SAID.adr-prefix:` and, where the project has several lanes, `SAID.lanes:`. -->

**CRITICAL: This file is an append-only historical record.**

- Never overwrite or strip detail from existing task entries
- When updating task status: change only the `Status:` line; add/update `### Fix`, and `### Notes` when there is something to say
- **Pre-commit amendment carve-out**: task entries not yet referenced in any commit (`git log --all --grep <task-id>` empty) MAY be amended in place - `### Decisions` and `### Acceptance`. Never delete prior detail. Once a commit references the task-id, append-only is strict.
- Keep all detail: decisions, trade-offs, lessons learned

## Authoring discipline (read before writing or closing tasks)

**Working folder vs task body.** `docs/working/<feature-id>/` is operator workspace - handoff drafts, scope refinements, wire-probe captures, transient authoring. Skills may read/write there across phases; the task body MUST NOT cite working-folder paths. The task body cites only durable artifacts: ADR / feature-spec / committed code.

**What goes here:** episodes - the title says the outcome in one line; then Status, Covers?, Why, Decisions?, Acceptance, then Fix and Notes? at close. A task says what must come out and on which surfaces; the builder finds the files and the way from the code. Section order is canonical; a part with nothing to say is left out, never written empty. An entry in an older form (Files, Priority, Refs, Problem, Approach, Reading list, Deviations, Gotchas, a summary table) stays as it is and still reads.

**What does NOT go here:**
- A list of files to change or to read, a way of building, steps, signatures. The builder finds them; a way the operator asked for is a line of `### Decisions`.
- Forward-looking rules (`must`, `always`, `never`, `frozen`, `convention`). -> ADR.
- `**Files added:**` / `**Files modified:**` blocks in `### Fix`. Files are derivable from `git log --name-only`.
- TDD red-green narratives. -> tests are the source of truth.
- Mid-task amendments (`Follow-up`, `Fix (post-review #2)`). -> new task IDs, append at the end.
- Sentences that repeat a referenced ADR/spec instead of pointing at it. -> a one-line cite.
- Historical narration of how the task evolved. -> git log is canonical for sequencing.
- Notes on friction with no effect on later work, or visible from the diff / test names / commit message alone. -> drop; they're noise.

**Operator questions (holds).** A task that depends on a question only the operator can answer carries the field `**Blocked-on question:** <id>` (a peer of Status / Covers, never a `###` section), and in `### Why` the question with its options, one line each, `- <id>-A: <option>`, one marked `(recommended)`. It is not closed, and not built except by `/said:impl <task-id> ahead` on the recommended option, until a line in this file's `## Lifted holds` section lifts it: `- <id> lifted-by: session <session id> -- "<the principal's words>" -- <date> [record: <path>:<line>]`, words that came in from outside the agent in that session. An answer lifts only the question it names, by its id, its number in the list shown or a quote; an "ok" that names none lifts the one open question the text just before it names. `[record: ...]`, optional, cites a record from before the question whose line quotes words the operator typed; it never lifts a task built ahead. A task with no such dependency carries no field.

**Close-of-task review** (run before changing Status to Done):

1. **Leak scan.** Any sentence reading as a forward-looking rule? Its home is the relevant ADR or `docs/ux/` file: draft the line in the working folder and show it; a text the operator guards (an ADR, `CLAUDE.md`, a rule registry, a template) is edited only on the operator's yes, and the task closes without waiting for it.
2. **What would mislead the next builder?** A surprising constraint, a library quirk, a way that does not work. Write it under `### Notes`; drop what the diff / test names show.
3. **A spec line the build made false?** Name it under `### Notes`; `/said:debrief` corrects the spec from there.
4. **Fill `### Fix`** as a single verification line (e.g. `Tests 142 -> 145; typecheck + lint clean.`), ending `Caught: inventory <n>, leak scan <n>.` when one of the two found something, plus optional one-line pointers to spec/ADR edits. No file enumeration, but a changed file the close does not commit is named, `Uncommitted: <path>, <path>.`: no commit names it yet.
5. **Bloat scan.** Re-read as someone who has only the linked ADR/spec + the diff + git log. Cut every sentence that adds nothing beyond those.

Report what moved, was added, or was cut before saving.

**`Status:`** - `Todo (<date>)`, `Backlog (<date>)`, `Done (<date>)` or `Canceled (<date>)`. The board prints the status from this line; the log keeps no status table.

**`Covers:`** - the line right after the status: the requirements of the spec the task builds (`REQ-PROJ01-02-list-shows-the-owner`), plus ids of the project's ledgers where it keeps them (a todo or backlog entry `@<ms>`, a UX rule `<rules-file>#<rule-id>`, a source anchor `<file>#<heading-id>`), separated by `, `. Left out when the task builds no requirement. Never a bare `R-` id: that is an earned rule.

**`### Decisions`** - only what is already decided and the code does not show, each with its source: an operator's decision, a boundary that must not be crossed, a source outside the repo.

**`### Acceptance`** - each line a thing to observe that names the surface where it shows (an HTTP endpoint, an MCP tool, a command, stored data, a document), one for every surface the task changes. The lines of the covered requirement are not repeated: `/said:accept` reads them with these. When they say it all, one line: `- [ ] REQ-PROJ01-02-list-shows-the-owner as the spec states it.`

**Feature close.** When the last task is Done, Inspect runs `/said:review-feature` first (it spawns the `said:feature-reviewer` agent, which reads the feature's sources, the spec and every task's `Covers:` ids against the build, one row per source item), then `/said:review-qa` and `/said:accept`. `/said:debrief` then appends the `## Debrief close` footer: its heading and one line.

---

## <FEAT><NN>-<LANE>-01: [The outcome, in one line]

**Status:** Todo (YYYY-MM-DD)
**Covers:** REQ-PROJ01-02-list-shows-the-owner

### Why
[What is wrong or missing today, and for whom; for a bug, its cause, if known.]

### Decisions
- [What is already decided and the code does not show, with its source. Nothing decided: leave the section out.]

### Acceptance
- [ ] [The surface, and what to observe there. A command only this task needs, such as `cd server && make test-one K=<expr>`.]

<!-- At close add `### Fix` (one line with the test result), and `### Notes` only when a spec line became false or the next builder would be misled. -->

---

<!-- Written by /said:debrief at the close, not before, since the board reads the heading as a closed feature: `## Debrief close (YYYY-MM-DD)` and one line, `- Close <n>: <first close, <count> tasks | reopen of <task ids>>`. A task closed below the last footer is a reopen, closed by the next footer. -->

## Lifted holds
<!-- One line per lifted `Blocked-on question` marker; see the holds paragraph above. Empty until a hold is lifted. -->
