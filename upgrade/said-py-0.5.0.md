# Upgrade playbook said-py-0.5.0 -- a requirement has a full id

- rollout: said-py-0.5.0
- plugin: said >=1.3.0
- from: said-py@0.4.1
- to: said-py@0.5.0
- after: said-py-0.4.1

One short pass that brings a lane stamped 0.4.1 onto said-py 0.5.0. A requirement is no longer `R2`: it has an id that says what it is and is the only one of its kind, `REQ-PROJ01-02-list-shows-the-owner`. Docs only: no code, command or dependency changes, no commit unless the project's rules or its owner ask for one.

## Preconditions

- **The plugin first:** said 1.3.0 or later is installed. An older one does not read a full id in `Covers:`.
- **The stamp** of the lane reads `SAID.starter: said-py@0.4.1`. A lane stamped below it walks the earlier playbooks first.
- **The source:** a checkout of the 0.5.0 release commit of the starter, in any folder. Below it is `R`.
- **Bash:** the blocks below are bash (in zsh, run `bash` first) and only read. `T` is the lane root. Each block exits 0 only when its step is done.

## Step 1 -- The two templates

In `docs/features/template.md` and `docs/features/template-tasks.md` the examples `R1`, `R2` and `R3` become full ids, as in `R`. The lane's own sections stay. Check with C1.

## Step 2 -- The ids given before

- **A feature that is open under `R<n>`** is finished under `R<n>`. A closed one stays as it is. A new one gets full ids: `REQ-<feature>-<NN>-<two to five words>`, the feature id without its dash. `/said:architect` and `/said:add-task` give them.
- **An id from outside** (a customer's list) stays, unchanged, beside ours: `REQ-PROJ01-03-list-exports-to-excel (FR-12)`.

## Step 3 -- Stamp the lane

Set by hand, last: `SAID.starter: said-py@0.5.0` in the `## Lane` block, proposed to the owner as a diff. Check with C2.

## Verify

**C1 -- the templates.** Expect `templates: ok`.

```bash
T="${T:-.}"
for f in template.md template-tasks.md; do
  [ -f "$T/docs/features/$f" ] || { echo "templates: $f absent"; exit 1; }
  if grep -nE '(^|[^A-Za-z0-9-])R[0-9]+([^A-Za-z0-9]|$)|REQ-<n>' "$T/docs/features/$f"; then echo "templates: $f shows the old id"; exit 1; fi
  grep -qE 'REQ-[A-Z]+[0-9]+-[0-9]{2}-[a-z]' "$T/docs/features/$f" || { echo "templates: $f shows no full id"; exit 1; }
done
echo "templates: ok"
```

**C2 -- the stamp.** Expect `SAID.starter: said-py@0.5.0`.

```bash
T="${T:-.}"
grep -nE 'SAID\.starter:[[:space:]]*said-py@0\.5\.0([^0-9]|$)' "$T/CLAUDE.md" || { echo "stamp: not 0.5.0"; exit 1; }
```
