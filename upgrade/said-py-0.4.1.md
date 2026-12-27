# Upgrade playbook said-py-0.4.1 -- a project always runs a process

- rollout: said-py-0.4.1
- plugin: said >=1.0.1
- from: said-py@0.4.0
- to: said-py@0.4.1
- after: said-py-0.4.0

One short pass that brings a lane stamped 0.4.0 onto said-py 0.4.1. A project always runs a process: one live line in the `## Process` section of its `CLAUDE.md` imports the process file. The starter's texts no longer offer to switch it off. A lane that runs a process takes the changed words of one ADR, one comment and two README lines, then the stamp. A lane with no live import adds the line first. A step already done is a no-op. **Docs only: no code or command changes, no paid run, no commit unless the project's owner asks.**

## Preconditions

- **said 1.0.1 first.** The lane has walked the said plugin's own playbook `said-1.0.1` (`upgrade/said-1.0.1.md` of the plugin's repository) to its stamp. Its Step 2 switches a process on; Step 1 here is then a no-op.
- **The stamp** of the lane reads `SAID.starter: said-py@0.4.0`. A lane stamped below it walks the earlier playbooks first, each with its own source and its own checks.
- **The source:** a checkout of the 0.4.1 release commit of the starter, in any folder. Below it is `R`.
- **The owner decides.** Each change of `CLAUDE.md` or an ADR is shown as exact lines and waits for a yes.
- **A lane whose `docs/` is a git repo of its own** changes and commits the files under `docs/` in that repo.
- **Bash:** the blocks below are bash (in zsh, run `bash` first) and only read. `T` is the lane root, `SAID_PLUGIN` the said plugin directory, the folder that holds `skills/`. Each block exits 0 only when its step is done.

## Step 1 -- The live import

Run C1. Nothing to do where it names a process. Else run `/said:setup --fix`: it offers a process file and the exact line, and writes them on the owner's yes. The line takes the place of the TODO or of the import in a comment. Check with C1.

## Step 2 -- The S01 copy

Replace the lane's copy of `ADR-PY-S01` with `R`'s file, body verbatim; keep any section the lane added. Since 0.4.0 one section changed, "The process is a file the instructions import", and one `**Amended:**` line came in. Check with C2.

## Step 3 -- The comment in `CLAUDE.md` and the README line

In the comment under `## Process` these words go: `; to switch the process off, comment out the import`. The rest of the comment stays, with the lane's own additions. `R`'s last sentence, on the TODO, is about the starter: a lane leaves it out.

In a lane that kept the starter's `README.md`, the line on `process-<id>.md` ends with `; replace or switch it off there`: these words go too. Its "Requires" line takes `R`'s text (said 1.0.1).

Check with C3.

## Step 4 -- Stamp the lane

Set by hand, last: `SAID.starter: said-py@0.4.1` in the `## Lane` block, proposed to the owner as a diff. Only on a lane that has walked said-py-0.4.0: after this stamp `/said:setup` no longer lists that playbook as owed. The stamp changes the `## Lane` block, so the test rows of every gate record read `gate owed` once. Set it together with the `SAID.version` stamp where both are due, and run `/said:review-qa <feature-id>` of an open feature after it, not before. Check with C4.

## Verify

**C1 -- the process.** Expect `process: <id> (@<file>)`.

```bash
T="${T:-.}"
OUT="$(python3 "${SAID_PLUGIN:?set to the said plugin directory}/skills/setup/setup_check.py" --root "$T" 2>&1)"
if printf '%s\n' "$OUT" | grep -F '[BLOCKER] ## Process'; then echo "process: none on"; exit 1; fi
printf '%s\n' "$OUT" | sed -n 's/^ *\(process: .*\)$/\1/p' | grep . || { echo "process: not checked (is the plugin 1.0.1 or later, and T the lane root?)"; exit 1; }
```

**C2 -- the S01 copy.** `R` is the checkout of the 0.4.1 release commit. Expect `S01 copy: ok`.

```bash
T="${T:-.}"
s=$(ls "${R:?set R to the checkout of the 0.4.1 release commit}"/docs/adr/ADR-*-S01-*.md 2>/dev/null | head -n 1)
f=$(ls "$T"/docs/adr/ADR-*-S01-*.md 2>/dev/null | head -n 1)
part() { awk '/^## /{p=0} /^## The process is a file the instructions import$/{p=1} p' "$1"; }
if [ -n "$s" ] && [ -n "$f" ] && grep -qF '(said-py 0.4.1:' "$f" && [ "$(part "$f")" = "$(part "$s")" ]; then echo "S01 copy: ok"
else echo "S01 copy: not 0.4.1 (${f:-absent})"; exit 1; fi
```

**C3 -- the comment.** Expect `comment: ok`.

```bash
T="${T:-.}"
[ -f "$T/CLAUDE.md" ] || { echo "comment: no CLAUDE.md under T"; exit 1; }
if grep -n 'to switch the process off' "$T/CLAUDE.md"; then echo "comment: still offers to switch the process off"; exit 1; fi
if grep -nF 'replace or switch it off there' "$T/README.md" 2>/dev/null; then echo "README: still offers to switch the process off"; exit 1; fi
echo "comment: ok"
```

**C4 -- the stamp.** Expect `SAID.starter: said-py@0.4.1`.

```bash
T="${T:-.}"
grep -nE 'SAID\.starter:[[:space:]]*said-py@0\.4\.1([^0-9]|$)' "$T/CLAUDE.md" || { echo "stamp: not 0.4.1"; exit 1; }
```
