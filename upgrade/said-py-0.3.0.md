# Upgrade playbook said-py-0.3.0 -- the process as an imported file, the release procedure

- rollout: said-py-0.3.0
- plugin: said >=0.28.0
- from: said-py@0.2.0
- to: said-py@0.3.0
- after: none

One ordered pass that brings a lane built from this starter onto said-py 0.3.0. A lane stamped 0.2.0 walks this one playbook; a lane stamped below 0.2.0 first brings its `## Lane` block and SAID phase lines to the 0.2.0 release (`CHANGELOG.md`). Release 0.3.0 moves the process out of `CLAUDE.md` into `docs/process-said.md`, imported from a new `## Process` section (`ADR-PY-S01` § The process is a file the instructions import), so a lane can switch the process off or run another one by changing one line. It also gives the lane its release procedure (`ADR-PY-S07`, named by an `R-RELEASE-01` line), a new commit policy (a task is committed to the feature branch when it closes green, the process's rule `R-PROCESS-COMMIT`, named by an `R-COMMIT-01` line the lane may rewrite) and a one-test target. Every step checks before it edits, so a step already done is a no-op. The source of every copied text is the starter at its 0.3.0 release commit, never a later one. **No engine edit, no new skill, no commit unless the project's owner asks.**

## Preconditions

- **Engine floor:** `said` 0.28.0 or later, as for 0.2.0; this release adds no engine need. No said skill reads `## Process`; the engine's scripts keep reading `## Lane` and `## Earned rules` in `CLAUDE.md`, which stay there.
- **The source:** a checkout of the 0.3.0 release commit of the starter, in any folder. Below it is `R`; the steps copy from it and the checks may compare with it.
- **The steps change files of the project, never a plugin.** A step that edits a file the project's owner keeps by hand (the instructions file `CLAUDE.md`, an ADR) proposes the exact lines, and the owner says yes per diff.
- **Bash:** the blocks below are bash (in zsh, run `bash` first). They only read: they write nothing, call no model and use no network. `T` is the lane root, the directory holding the `CLAUDE.md` with the `## Lane` block. Each block prints what it found and exits 0 only when its step is done.

## Order (each step presupposes the prior)

The ADR copies first: they state the rules the next steps apply. The stamp goes last: a stamp set before the other steps claims a walk that has not happened.

## Step 1 -- Re-propagate S01 and add S07

1. Replace the lane's copy of `ADR-PY-S01` with `R`'s 0.3.0 file, body verbatim, keeping any section the lane added of its own.
2. Copy `R`'s `docs/adr/ADR-PY-S07-release-procedure.md`, body verbatim, and replace its `## This lane` section with the lane's own facts: its tag shape, its default branch, who pushes. The starter's values are placeholders; C1 cannot tell them from the lane's, so the owner confirms them.
3. Add the S07 rows to `docs/adr/README.md` (Quick Reference and Index), as in `R`.

Check with C1.

## Step 2 -- The process moves to `docs/process-said.md`

1. **Write `docs/process-said.md`** from `R`'s file. Its first part, "The process in brief", and its `## Process rules` and `## Feature organization` sections are copied as they stand. Its sections below that hold the lines this step moves; where the lane changed one of them, the lane's wording moves, not `R`'s; the per-change loop (no approval step, the new commit policy) and the Act and Inspect lines of the SAID workflow are taken from `R`.
2. **Move these out of `CLAUDE.md`**, whole, into `docs/process-said.md` (the manifest; C2 reads the same list):
   - the `## Lane` prose: the line "Single lane - this project is one lane. ..." and the paragraph "A **lane** is a tree that owns a full SAID cycle. Single-lane work is `said!`; ...", replaced by `R`'s one line "SAID lane definition. ...", removed and not moved;
   - the whole `## Workflow Process` and `## SAID workflow - the said: plugin` sections;
   - the line "**Commit Policy**: NEVER commit without explicit user request" of Claude Code Reminders, removed and not moved (the process's "Who commits" line replaces it);
   - the whole `## Task Log Rules` section;
   - the row "Feature spec template" of Implementation References, the lines "Feature development ->" and "New feature ->" of Context Loading Strategy, the row "Feature specs" of the Navigation Map and the line "Feature / task log updated" of Quality Gates, removed and not moved (the process's `## Feature organization` replaces them).
3. **Add the `## Process` section** right after `## Earned rules`, as in `R`'s `CLAUDE.md`: the sentence naming the process, the comment on how to change it or switch it off, then the one live line `@docs/process-said.md`. `R`'s own line is the TODO comment `<!--TODO: @docs/process-<id>.md-->`; an existing lane has run SAID, so it writes the live line and keeps the process switched on. Step 4 later adds the `R-RELEASE-01` and `R-COMMIT-01` lines at the end of `## Earned rules`, above this section. The process's rules stay in `docs/process-said.md`; `CLAUDE.md` gets no copy of them.
4. Add the File Structure line for the process file and the `features/` line, as in `R`.
5. **Bring these `CLAUDE.md` lines to `R`'s wording:**
   - the `## Lane` prose line "SAID lane definition. ..." (item 2 removes the old one);
   - the intro sentence of `## Significant ADRs (skill-referenced)` and its first column header, "SAID shortname";
   - the heading `## Earned rules` and the line under it, "Full context in linked ADR or files:";
   - the Claude Code Reminders line "**Before starting a unit of work (feature, task)**, re-read the process rules ...", right after the `## Earned rules` reminder.

Propose the `CLAUDE.md` diff to the owner as one diff. Check with C2. Optional, needs a signed-in `claude`: `sh upgrade/import-off-check.sh` from `R` prints `live: expanded`, `span: not-expanded`, `html: not-expanded` on the lane's Claude Code.

## Step 3 -- The one-test target

Add `R`'s `test-one` target to `server/Makefile` (and to its `.PHONY` line), and its line to Development Commands in `CLAUDE.md`. Check with C3.

## Step 4 -- The release and commit lines and hard constraints

1. Add `R`'s `R-RELEASE-01` and `R-COMMIT-01` lines, in that order, as the last lines of `## Earned rules`, proposed to the owner as a diff. A lane whose commit policy is not the process's writes its own `R-COMMIT-01` line instead, pointing to its own record.
2. Add `## Hard constraints` at the end of the file, after the project part, as in `R`, empty or with the owner's standing directives.

Check with C4.

## Step 5 -- Stamp the lane

The lane's own `CHANGELOG.md`, if it keeps one, is its own history: the starter's entry is not copied into it.

Set by hand, last, after the walk: `SAID.starter: said-py@0.3.0` in the `## Lane` block, proposed to the owner as a diff, never written by this step. Check with C5.

## Verify

**C1 -- the ADR copies.** Expect `S01 copy: ok`, `S07 copy: ok`, `S07 indexed: ok`.

```bash
T="${T:-.}"; N=0
f=$(ls "$T"/docs/adr/ADR-*-S01-*.md 2>/dev/null | head -n 1)
if [ -n "$f" ] && grep -qF "## The process is a file the instructions import" "$f"; then echo "S01 copy: ok"; else echo "S01 copy: not 0.3.0 (${f:-absent})"; N=$((N+1)); fi
g=$(ls "$T"/docs/adr/ADR-*-S07-release-procedure.md 2>/dev/null | head -n 1)
if [ -n "$g" ] && grep -q '^## This lane' "$g" && grep -qF -- '- **Tag shape:**' "$g"; then echo "S07 copy: ok"; else echo "S07 copy: absent or no This lane facts (${g:-absent})"; N=$((N+1)); fi
if grep -qE 'ADR-[A-Z]+-S07-release-procedure|ADR-[A-Z]+-S07 ' "$T/docs/adr/README.md"; then echo "S07 indexed: ok"; else echo "S07 indexed: no"; N=$((N+1)); fi
exit $N
```

**C2 -- the process split.** Expect every moved line `out of CLAUDE.md` and `in process-said.md`, every removed line and `**Commit Policy**` `removed from CLAUDE.md`, every reworded line `in CLAUDE.md`, `process section: ok`, `live imports: 1`, `import target: docs/process-said.md ok`.

```bash
T="${T:-.}"; N=0; C="$T/CLAUDE.md"; P="$T/docs/process-said.md"
[ -f "$P" ] || { echo "docs/process-said.md: absent"; exit 1; }
while IFS= read -r m; do
  [ -z "$m" ] && continue
  if grep -qF -- "$m" "$C"; then echo "still in CLAUDE.md: $m"; N=$((N+1)); else echo "out of CLAUDE.md: $m"; fi
  if grep -qF -- "$m" "$P"; then echo "in process-said.md: $m"; else echo "missing from process-said.md: $m"; N=$((N+1)); fi
done <<'MOVED'
## Workflow Process
## SAID workflow
## Task Log Rules
MOVED
while IFS= read -r m; do
  if grep -qF -- "$m" "$C"; then echo "still in CLAUDE.md: $m"; N=$((N+1)); else echo "removed from CLAUDE.md: $m"; fi
done <<'REMOVED'
Single lane - this project is one lane.
A **lane** is a tree
| Skill shortname |
## Earned rules (full context in linked ADR)
| Feature spec template
- Feature development ->
- New feature ->
| Feature specs
Feature / task log updated
REMOVED
while IFS= read -r m; do
  if grep -qF -- "$m" "$C"; then echo "in CLAUDE.md: $m"; else echo "missing from CLAUDE.md: $m"; N=$((N+1)); fi
done <<'REWORDED'
SAID lane definition. Every path below is relative to this lane's root.
This table binds SAID STARTER ADRs shortnames
| SAID shortname |
Full context in linked ADR or files:
**Before starting a unit of work (feature, task)**, re-read the process rules
REWORDED
if grep -qF -- '**Commit Policy**' "$C"; then echo "still in CLAUDE.md: **Commit Policy**"; N=$((N+1)); else echo "removed from CLAUDE.md: **Commit Policy**"; fi
er=$(grep -n '^## Earned rules' "$C" | head -1 | cut -d: -f1); pr=$(grep -n '^## Process$' "$C" | head -1 | cut -d: -f1)
if [ -n "$pr" ] && [ -n "$er" ] && [ "$pr" -gt "$er" ]; then echo "process section: ok"; else echo "process section: absent or above Earned rules"; N=$((N+1)); fi
L=$(grep -cE '^@docs/process-[a-z0-9-]+\.md[[:space:]]*$' "$C"); echo "live imports: $L"; [ "$L" -eq 1 ] || N=$((N+1))
for i in $(grep -E '^@docs/process-[a-z0-9-]+\.md[[:space:]]*$' "$C" | sed 's/^@//; s/[[:space:]]*$//'); do [ -f "$T/$i" ] && echo "import target: $i ok" || { echo "import target: $i missing"; N=$((N+1)); }; done
exit $N
```

A lane that has switched its process off on purpose reads `live imports: 0` here; that is its choice, not a failed step. The starter's own tree reads the same: it ships the import as a TODO.

**C3 -- the one-test target.** Expect `test-one target: ok`, `test-one documented: ok`.

```bash
T="${T:-.}"; N=0
grep -q '^test-one:' "$T/server/Makefile" && echo "test-one target: ok" || { echo "test-one target: absent"; N=$((N+1)); }
grep -qF 'make test-one' "$T/CLAUDE.md" && echo "test-one documented: ok" || { echo "test-one documented: no"; N=$((N+1)); }
exit $N
```

**C4 -- the release and commit lines, the process rules and hard constraints.** Expect `release line: ok (<path>)`, `commit line: ok (<path>)`, `R-PROCESS-UNIT in process rules: ok`, `R-PROCESS-COMMIT in process rules: ok`, `R-PROCESS-DONE in process rules: ok`, `process rules not in CLAUDE.md: ok`, `hard constraints: ok`.

```bash
T="${T:-.}"; N=0
r=$(grep -E '^- \*\*R-RELEASE-01\*\* .*-> docs/adr/ADR-[A-Z]+-S07-release-procedure\.md$' "$T/CLAUDE.md" | sed 's/.*-> //')
if [ -n "$r" ] && [ -f "$T/$r" ]; then echo "release line: ok ($r)"; else echo "release line: absent or its file missing"; N=$((N+1)); fi
c=$(grep -E '^- \*\*R-COMMIT-01\*\* .*-> ' "$T/CLAUDE.md" | head -1 | sed 's/.*-> //; s/#.*//')
if [ -n "$c" ] && [ -f "$T/$c" ]; then echo "commit line: ok ($c)"; else echo "commit line: absent or its file missing"; N=$((N+1)); fi
for id in R-PROCESS-UNIT R-PROCESS-COMMIT R-PROCESS-DONE; do
  if awk '/^## Process rules$/{f=1;next} /^## /{f=0} f' "$T/docs/process-said.md" | grep -qE "^- \*\*$id\*\* - "; then echo "$id in process rules: ok"; else echo "$id: absent from the process's ## Process rules"; N=$((N+1)); fi
done
if grep -qE '^## Process rules|^- \*\*R-PROCESS-' "$T/CLAUDE.md"; then echo "process rules copied into CLAUDE.md"; N=$((N+1)); else echo "process rules not in CLAUDE.md: ok"; fi
grep -q '^## Hard constraints' "$T/CLAUDE.md" && echo "hard constraints: ok" || { echo "hard constraints: absent"; N=$((N+1)); }
exit $N
```

**C5 -- the stamp.** Expect `SAID.starter: said-py@0.3.0`.

```bash
T="${T:-.}"
grep -nE '^- SAID\.starter:[[:space:]]*said-py@0\.3\.0[[:space:]]*$' "$T/CLAUDE.md" || { echo "stamp: not 0.3.0"; exit 1; }
```
