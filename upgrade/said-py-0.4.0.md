# Upgrade playbook said-py-0.4.0 -- the short task and spec forms of said 1.0.0

- rollout: said-py-0.4.0
- plugin: said >=1.0.0
- from: said-py@0.3.1
- to: said-py@0.4.0
- after: said-py-0.3.1

One ordered pass that brings a lane built from this starter onto said-py 0.4.0. A lane stamped 0.3.1 walks this one playbook; a lane stamped below it walks the earlier playbooks first. The release follows said 1.0.0: the templates, the process file, one ADR copy, and the lines of `CLAUDE.md`, the QA checklist and the UX pages that named what is gone. One gate goes: `R-GATE-RULES`, which nothing can satisfy any more. No code, command or `SAID.reviewers:` value changes. Every step checks before it edits, so a step already done is a no-op. **Docs only: no engine edit, no new skill, no commit unless the project's owner asks.**

## Preconditions

- **said 1.0.0 first.** The lane has walked the said plugin's own playbook `said-1.0.0` (`upgrade/said-1.0.0.md` of the plugin's repository) up to its stamp `SAID.version: said@1.0.0`. It asks again the questions that open tasks wait on, removes Checkers the plugin no longer has and names the scripts of your own to mend. Where it replaces the two templates, use the files of step 2 below. The two playbooks meet in the templates and the QA checklist: what one has done is a no-op in the other.
- **The source:** a checkout of the 0.4.0 release commit of the starter, in any folder. Below it is `R`; the steps copy from it.
- **The steps change files of the project, never a plugin.** A step that edits a file the project's owner keeps by hand (`CLAUDE.md`, an ADR, a rules page, a checklist) proposes the exact lines, and the owner says yes per diff.
- **Bash:** the blocks below are bash (in zsh, run `bash` first). They only read: they write nothing, call no model and use no network. `T` is the lane root, the directory holding the `CLAUDE.md` with the `## Lane` block. Each block prints what it found and exits 0 only when its step is done.

## Order (each step presupposes the prior)

The ADR copy first, then the forms, then the pages that speak of them. The stamp goes last: a stamp set before the other steps claims a walk that has not happened.

## Step 1 -- Re-propagate S04

Replace the body of the lane's copy of `ADR-PY-S04` with `R`'s file, and keep any section the lane added. Two lines change: the Problem paragraph states the stamp rule in words, where it named a record that only the plugin's own repo holds, and the last line of the record names the lane's own stack record (`ADR-PY-S02` in `R`). Check with C1.

## Step 2 -- The templates, the features page and the process file

1. **`docs/features/template.md` and `docs/features/template-tasks.md`:** bring to `R`'s text. The lane keeps its id shape (`<FEAT><NN>-PY-<NN>` in `R`), its surfaces and any section it added. The spec is Purpose, Non-goals, Sources and Requirements, each requirement with its acceptance lines. A task is an outcome title, Status, Covers, Why, Decisions and Acceptance, then `### Fix` and `### Notes` at its close; a held task carries its question with the options, and an answer lifts only the question it names. Specs and tasks already written stay as they are; they still read.
2. **`docs/features/README.md`:** the `/said:add-task` line shows `[bug] [lane=<LANE>]`; a priority does nothing any more. The gates sentence of its template line reads as in `R`.
3. **`docs/process-said.md`:** take `R`'s file whole. In it `/said:review-ux` runs once a feature, before `/said:review-qa`, and at a task's close only where the task asks for it. A lane that changed its copy carries its own lines over by hand and shows them to the owner. A lane that runs another process, its own `docs/process-<id>.md`, skips this item; C2 then reads `process: another`.

Optional: a lane whose `R-COMMIT-01` line points to a record of its own, and that wants a held task built before the owner's answer, names the form there: "A held task built ahead (`/said:impl <task-id> ahead`) is committed when its checks pass, and again at its close." Without it a held task is not built, as before.

Check with C2.

## Step 3 -- The `CLAUDE.md` lines

Propose to the owner as one diff:

1. In the shortname table, the `earn-its-place-ADR` row names `/said:review-qa` alone: `/said:debrief` no longer reads it.
2. The sentence that starts "A task's `Refs:` line may cite" gives way to `R`'s "A rule line or a task cites either the shortname or the ADR path. ...".

Check with C3.

## Step 4 -- The rule pages

1. **`docs/qa/feature-qa-checklist.md`:** delete the whole `R-GATE-RULES` section, its clause under the bundle command and its place in the count of the header. The gate asked for a `Rules applied:` line in each closed task and for a script that said 1.0.0 no longer has, so it can never pass again. Bring the header, the introduction and the `/said:review-qa` line of Enforcement to `R`'s text. The header's token changes with the rules (`QAC-PY-G2, 4 checks` in `R`); a lane with gates of its own counts its own.
2. **`docs/ux/feature-ux-rules.md`:** both sentences "No token/count echoed -> the consumer HALTs." become "A missing token or count is a remark.": a missing header line stops no gate since said 1.0.0. The rules, their count and their tokens do not change.
3. **`docs/ux/README.md`,** Proof of load: a missing or wrong header is a remark, and the rules read still stand.
4. **`README.md`:** a lane that kept the starter's file brings its "Requires" line and its `qa/feature-qa-checklist.md` line to `R`'s text.

Check with C4.

## Step 5 -- Stamp the lane

Set by hand, last, after the walk: `SAID.starter: said-py@0.4.0` in the `## Lane` block, proposed to the owner as a diff, never written by this step. `SAID.version:` was set by the plugin's own steps (Preconditions) and stays as the lane has it, said@1.0.0 or later. Check with C5, then run the lane's `SAID.commands:` line: it passes as it did before the walk, since no step touches code.

## Verify

**C1 -- the ADR copy.** Expect `S04 copy: ok`.

```bash
T="${T:-.}"
f=$(ls "$T"/docs/adr/ADR-*-S04-versions-and-upgrades.md 2>/dev/null | head -n 1)
if [ -n "$f" ] && grep -qF "a hand-set marker per release, a release history, marker not migration" "$f" && ! grep -qF "(the stamp rule: the marker, the release history" "$f"; then echo "S04 copy: ok"; else echo "S04 copy: not 0.4.0 (${f:-absent})"; exit 1; fi
```

**C2 -- the templates and the process.** Expect `spec template: ok`, `tasks template: ok`, `features page: ok`, `process: ok` (or `process: another`).

```bash
T="${T:-.}"; N=0; F="$T/docs/features"
if grep -q '^## Requirements' "$F/template.md" && grep -q '^## Purpose' "$F/template.md" && ! grep -qE '^## (What & Why|Acceptance Criteria|Definition of Done|Feature Tasks|Context to load)' "$F/template.md"; then echo "spec template: ok"; else echo "spec template: older form"; N=$((N+1)); fi
if grep -q '^### Why' "$F/template-tasks.md" && grep -qF '**Covers:**' "$F/template-tasks.md" && grep -qF -- '`- <id>-A: <option>`' "$F/template-tasks.md" && ! grep -qE '^### (Problem|Approach|Reading list)|^\*\*(Priority|Refs|Files):' "$F/template-tasks.md"; then echo "tasks template: ok"; else echo "tasks template: older form"; N=$((N+1)); fi
if grep -qF '[priority=' "$F/README.md"; then echo "features page: still names a priority"; N=$((N+1)); else echo "features page: ok"; fi
P="$T/docs/process-said.md"
if grep -qE '^@docs/process-' "$T/CLAUDE.md" && ! grep -qE '^@docs/process-said\.md' "$T/CLAUDE.md"; then echo "process: another"
elif grep -qF 'is committed when its checks pass, and again at its close' "$P" && grep -qF '/said:review-ux <feature-id>' "$P" && ! grep -qF 'Rules applied:' "$P"; then echo "process: ok"
else echo "process: not 0.4.0"; N=$((N+1)); fi
exit $N
```

**C3 -- the `CLAUDE.md` lines.** Expect `shortname row: ok`, `Refs line: gone`.

```bash
T="${T:-.}"; N=0; C="$T/CLAUDE.md"
if grep -E '^\| earn-its-place-ADR ' "$C" | grep -qF '/said:debrief'; then echo "shortname row: still names /said:debrief"; N=$((N+1)); else echo "shortname row: ok"; fi
if grep -qF 's `Refs:` line may cite' "$C"; then echo "Refs line: still there"; N=$((N+1)); else echo "Refs line: gone"; fi
exit $N
```

**C4 -- the rule pages.** Expect `rules gate: gone`, `gate count: ok (<n>)`, `halt lines: gone`.

```bash
T="${T:-.}"; N=0; Q="$T/docs/qa/feature-qa-checklist.md"
if [ ! -f "$Q" ]; then echo "checklist: absent"; N=$((N+1)); else
if grep -nE 'R-GATE-RULES|earned-rules\.py|Rules applied' "$Q"; then echo "rules gate: still there"; N=$((N+1)); else echo "rules gate: gone"; fi
h=$(grep -oE 'token [A-Z0-9-]+, [0-9]+ checks' "$Q" | head -n 1 | grep -oE '[0-9]+ checks' | grep -oE '[0-9]+')
c=$(grep -cE '^## R-GATE-' "$Q")
if [ "$h" = "$c" ]; then echo "gate count: ok ($c)"; else echo "gate count: header ${h:-none}, file $c"; N=$((N+1)); fi
fi
if grep -nE 'the consumer HALTs|HALT, never a silent default' "$Q" "$T/docs/ux/feature-ux-rules.md" "$T/docs/ux/README.md"; then echo "halt lines: still there"; N=$((N+1)); else echo "halt lines: gone"; fi
exit $N
```

**C5 -- the stamp.** Expect `SAID.starter: said-py@0.4.0`.

```bash
T="${T:-.}"
grep -nE '^- SAID\.starter:[[:space:]]*said-py@0\.4\.0[[:space:]]*$' "$T/CLAUDE.md" || { echo "stamp: not 0.4.0"; exit 1; }
```
