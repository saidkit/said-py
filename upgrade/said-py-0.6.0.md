# Upgrade playbook said-py-0.6.0 -- a project's own records get the id of its lane

- rollout: said-py-0.6.0
- plugin: said >=1.6.0
- from: said-py@0.5.0
- to: said-py@0.6.0
- after: said-py-0.5.0

One walk that brings a lane onto said-py 0.6.0. The starter's records keep their names, `ADR-PY-S<NN>`. The project's own records, `ADR-PY-<NNN>`, are named after the lane, `ADR-<id>-<NNN>`, with the same numbers. Said 1.6.0 and later block a lane whose own prefix is the starter's name. Docs and comments only: no code, command or dependency changes. One commit.

A lane whose `SAID.adr-prefix:` is already its own skips Steps 1 to 3 and takes the changed texts (Step 4).

## Preconditions

All of these hold, else the walk waits:

1. **No open branch that will be merged.** No feature is in work. A branch that must stay is walked the same way, in its own commit, before its merge.
2. **A clean tree:** `git status --porcelain --untracked-files=no` prints nothing.
3. **Green checks:** the lane's `SAID.commands:` passes. A check that is red already is written down first.
4. **The id is known.** It says what the lane is in its project (`WEB`, `BE`, `APP`), never the starter's name and never a feature's id. The owner names it; a token the lane already has in a `SAID.lanes:` line is taken, unless it is the starter's name. A project that has features may take the prefix they share, `SITE` of `SITE-10`, when it says what the lane is. Where the walk renames, `git grep "ADR-<id>-"` finds nothing before it.

Also:

- **The owner's word** for this project. Each change of `CLAUDE.md` or an ADR is shown as exact lines and waits for a yes.
- **The plugin first:** said 1.6.0 or later is installed.
- **The stamp** reads `SAID.starter: said-py@0.5.0`. A lane stamped lower may walk Steps 1 to 4 now, which need nothing of the earlier playbooks, but its stamp stays until those are walked.
- **The source:** a checkout of the 0.6.0 release commit of the starter, in any folder. Below it is `R`.
- **Several repos** (code and docs apart): walk and commit each one. The names for the map come from the one that holds the records.
- **Two lanes with records under `ADR-PY-`** in one repo: stop and ask the owner; one search cannot tell them apart.
- **Bash:** run the blocks in one bash shell (in zsh, run `bash` first), from the root of the repository, on a branch of its own.

## Start

Set the id and, if the lane is not the repository's root, its folder. Then paste the block. A new shell needs it again.

```bash
NEW="${NEW:?set NEW to the id of the lane first, for example NEW=BE}"
OLD=PY
L="${L:-.}"              # the lane's folder, from the repository's root
A="$L/docs/adr"
LIVE=(':(exclude)working/*' ':(exclude)*docs/working/*' ':(exclude)*.tasks.md' ':(exclude)*CHANGELOG*')
# LIVE+=(':(exclude)web/src/vendor/*')   # one line for each folder of copies, see Step 1
grep -n 'SAID\.adr-prefix:' "$L/CLAUDE.md"
```

`ADR-PY-*` in that line: walk all the steps. A prefix of the lane's own: `NEW` is its id, go to Step 4.

```bash
git switch -c "chore/adr-$NEW"
git status --porcelain --untracked-files=no
git grep -n "ADR-$NEW-" -- "${LIVE[@]}"    # prints nothing where the walk renames
```

## Step 1 -- Count, and leave the copied files out

```bash
git grep -ohE "ADR-$OLD-S[0-9]{2}" | wc -l                        # the starter's names: keep the number
git grep -ohE "ADR-$OLD-[0-9]{3}" -- "${LIVE[@]}" | wc -l          # your names in living files
git grep -lE "ADR-$OLD-[0-9]{3}" -- "${LIVE[@]}"                   # the files that hold them
```

Working notes, task logs and changelogs are history and keep the old names. A file that a script copies from another repository keeps them too: the next copy would bring them back, and the change belongs to that repository. Look through the list for such files. For each folder of them add a `LIVE+=` line to the Start block, like the one in its comment, then paste the block again and count again.

## Step 2 -- Rename the records, then the names

Only a name with three digits changes, so a record of the starter cannot match. Task ids stay: `SAID.id-shape:`, `SAID.lanes:` and the task logs are not changed, and no lane key is added.

```bash
git ls-files -z "$A/ADR-$OLD-[0-9][0-9][0-9]-*.md" | while IFS= read -r -d '' f; do git mv "$f" "${f/ADR-$OLD-/ADR-$NEW-}"; done
git grep -lzIE "ADR-$OLD-[0-9]{3}" -- "${LIVE[@]}" | while IFS= read -r -d '' f; do perl -pi -e "s/ADR-$OLD-(?=[0-9]{3})/ADR-$NEW-/g" "$f"; done
```

A name of your record inside a copied starter record changes too. A later upgrade that replaces that record brings the old name back: run C1 again after it.

## Step 3 -- The map

It leads from history to the record, and it is the one place where an old name stays. Run it once, after Step 2. A lane with no record of its own needs no map.

```bash
if [ -n "$(git ls-files "$A/ADR-$NEW-[0-9][0-9][0-9]-*.md")" ]; then
  { printf '\n## Former names\n\n'
    git ls-files "$A/ADR-$NEW-[0-9][0-9][0-9]-*.md" | sed -E "s|.*/ADR-$NEW-([0-9]{3}).*|- ADR-$OLD-\1 is now ADR-$NEW-\1|"
  } >> "$A/README.md"
fi
```

## Step 4 -- The texts, by hand

The search shows the general forms left. Read each line: a line that means your records gets your id, a line that means the starter's gets `S` (`ADR-PY-S*`).

```bash
git grep -nE "ADR-$OLD-([^S]|\$)" -- "${LIVE[@]}" | grep -vE "is now ADR-$NEW-[0-9]{3}"
```

Then take the changed lines of `R`. Where `R` writes `<LANE>`, write your id. The lane's own sections and rows stay.

- `CLAUDE.md`: `SAID.adr-prefix: ADR-<id>-*`.
- `CLAUDE.md`: the lines that show where records lie name the two kinds apart, the starter's and the lane's own.
- `docs/adr/README.md`: the two kinds, the lane's own rows in a table of their own, the naming section, "Creating a new ADR". `## Former names` stays.
- `docs/adr/template.md`: the title.
- `docs/features/template.md`: the two lines under "Sources".
- `docs/features/template.md`: a requirement carries the line `Breaks when:`, with what a person sees when it does not hold. Said 1.4.6 and later write it.
- `docs/qa/feature-qa-checklist.md`: no skill starts the surface Checker; the operator may run it by hand.

`docs/features/template-tasks.md` is not changed: task ids stay.

## Step 5 -- Stamp and commit

Set by hand: `SAID.starter: said-py@0.6.0` in the `## Lane` block, proposed to the owner as a diff. A lane stamped lower than said-py@0.5.0 leaves its stamp. Run the checks below, then commit once, by the project's commit rule, with the old and the new prefix in the message. Merge and push are the owner's word.

**Way back:** before the merge, drop the branch; after it, `git revert` of the one commit.

## Verify

Read-only, after the Start block and before the commit. Each block exits 0 only when its step is done, but for C3 and C4, which you read.

**C1 -- no old name, no placeholder.** Expect `names: ok`. A search that shows the map only is right.

```bash
(
left=$(git grep -nE "ADR-$OLD-([^S]|\$)|ADR-<LANE>" -- "${LIVE[@]}" | grep -vE "is now ADR-$NEW-[0-9]{3}")
[ -z "$left" ] || { printf '%s\n' "$left"; echo "names: old or unfilled names left"; exit 1; }
echo "names: ok"
)
```

**C2 -- the index.** Expect `index: ok`.

```bash
(
[ -f "$A/README.md" ] || { echo "index: no $A/README.md"; exit 1; }
miss=0
for n in $(grep -vE "is now ADR-$NEW-" "$A/README.md" | grep -oE "ADR-($OLD|$NEW)-(S[0-9]{2}|[0-9]{3})" | sort -u); do
  ls "$A/$n"-*.md >/dev/null 2>&1 || { echo "index: no file for $n"; miss=1; }
done
[ "$miss" = 0 ] || exit 1
echo "index: ok"
)
```

**C3 -- the starter's names.** The number of Step 1, plus the lines you gave an `S` in Step 4 or took from `R`.

```bash
git grep -ohE "ADR-$OLD-S[0-9]{2}" | wc -l
```

**C4 -- names only.** It prints the changed lines that differ by more than the id: your edits of Step 4, the map and the stamp, and nothing else. No line of code outside a comment or a text is among the changes.

```bash
git diff HEAD -M -U0 | awk -v new="ADR-$NEW-" -v old="ADR-$OLD-" '
  /^(\+\+\+|---) / || !/^[-+]/ { next }
  { k = substr($0, 2); gsub(new, old, k); n[k]++; line[NR] = $0; key[NR] = k }
  END { for (i = 1; i <= NR; i++) if (i in line && n[key[i]] == 1) print line[i] }'
```

**C5 -- the setup check.** `SAID_PLUGIN` is the said plugin's folder, the one that holds `skills/`. Expect `setup: adr-prefix ok`.

```bash
(
out=$(python3 "${SAID_PLUGIN:?set to the said plugin folder}/skills/setup/setup_check.py" --root "$L" 2>&1)
printf '%s\n' "$out" | grep -q '^ledger:' || { echo "setup: did not run"; exit 1; }
if printf '%s\n' "$out" | grep -F 'SAID.adr-prefix'; then exit 1; fi
echo "setup: adr-prefix ok"
)
```

**C6 -- the stamp.** Expect `SAID.starter: said-py@0.6.0`. A lane that leaves its stamp (Step 5) skips this block.

```bash
grep -nE 'SAID\.starter:[[:space:]]*said-py@0\.6\.0([^0-9]|$)' "$L/CLAUDE.md"
```

Then the lane's `SAID.commands:`: as green as before the walk.
