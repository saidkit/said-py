# Upgrade playbook said-py-0.3.1 -- the conventions commit line goes

- rollout: said-py-0.3.1
- plugin: said >=0.28.0
- from: said-py@0.3.0
- to: said-py@0.3.1
- after: said-py-0.3.0

One ordered pass that brings a lane built from this starter onto said-py 0.3.1. A lane stamped 0.3.0 walks this one playbook; a lane stamped below 0.3.0 walks the 0.3.0 playbook first. Release 0.3.0 made the commit policy the process's rule `R-PROCESS-COMMIT` (a task is committed to the feature branch when it closes green), named in `CLAUDE.md` by an `R-COMMIT-01` line the lane may rewrite; `docs/conventions.md` still said "No commits without an explicit request.", which contradicts it. Release 0.3.1 removes that line, so `R-COMMIT-01` is the one statement of the commit policy. Every step checks before it edits, so a step already done is a no-op. **Docs only: no engine edit, no new skill, no commit unless the project's owner asks.**

## Preconditions

- **Engine floor:** `said` 0.28.0 or later, as for 0.3.0; this release adds no engine need.
- **The lane has walked 0.3.0:** its `CLAUDE.md` holds an `R-COMMIT-01` line in `## Earned rules`.
- **The steps change files of the project, never a plugin.** A step that edits a file the project's owner keeps by hand proposes the exact lines, and the owner says yes per diff.
- **Bash:** the blocks below are bash (in zsh, run `bash` first). They only read: they write nothing, call no model and use no network. `T` is the lane root, the directory holding the `CLAUDE.md` with the `## Lane` block. Each block prints what it found and exits 0 only when its step is done.

## Step 1 -- The conventions commit line

Remove "No commits without an explicit request." from the lane's `docs/conventions.md`, proposed to the owner as a diff; the lines around it stay. A lane whose commit policy is not the process's keeps its own wording, and its `R-COMMIT-01` line points to the record that states it (it may be `docs/conventions.md`); C1 then reads `still in docs/conventions.md`, the owner's choice. Check with C1: it also checks that the file the `R-COMMIT-01` line links exists.

## Step 2 -- Stamp the lane

Set by hand, last, after the walk: `SAID.starter: said-py@0.3.1` in the `## Lane` block, proposed to the owner as a diff, never written by this step. Check with C2.

## Verify

**C1 -- the commit policy in one place.** Expect `conventions commit line: gone`, `commit line: ok (<path>)`.

```bash
T="${T:-.}"; N=0; V="$T/docs/conventions.md"
if [ -f "$V" ] && grep -qiE 'no commits without (an )?explicit (user )?request' "$V"; then echo "conventions commit line: still in docs/conventions.md"; N=$((N+1)); else echo "conventions commit line: gone"; fi
c=$(grep -E '^- \*\*R-COMMIT-01\*\* .*(->|→) ' "$T/CLAUDE.md" | head -1 | sed -E 's/.*(->|→) //; s/`//g; s/#.*//; s/[[:space:]]*$//')
if [ -n "$c" ] && [ -f "$T/$c" ]; then echo "commit line: ok ($c)"; else echo "commit line: absent or its file missing"; N=$((N+1)); fi
exit $N
```

**C2 -- the stamp.** Expect `SAID.starter: said-py@0.3.1`.

```bash
T="${T:-.}"
grep -nE '^- SAID\.starter:[[:space:]]*said-py@0\.3\.1[[:space:]]*$' "$T/CLAUDE.md" || { echo "stamp: not 0.3.1"; exit 1; }
```
